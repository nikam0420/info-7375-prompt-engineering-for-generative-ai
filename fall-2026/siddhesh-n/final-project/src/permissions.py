"""CheckedSQL restricted analytical SQL permission policy."""

import sqlglot
from sqlglot import exp
from sqlglot.errors import ParseError


APPROVED_SCHEMA = {
    "orders": {
        "order_id",
        "order_date",
        "status",
        "order_total_cents",
    },
    "order_items": {
        "item_id",
        "order_id",
        "product",
        "quantity",
        "item_total_cents",
    },
    "refunds": {
        "refund_id",
        "order_id",
        "refund_amount_cents",
    },
}

APPROVED_TABLES = frozenset(APPROVED_SCHEMA)

ALLOWED_NODES = {
    exp.Select,
    exp.From,
    exp.Table,
    exp.Identifier,
    exp.Column,
    exp.Star,
    exp.Alias,
    exp.TableAlias,
    exp.Where,
    exp.EQ,
    exp.NEQ,
    exp.GT,
    exp.GTE,
    exp.LT,
    exp.LTE,
    exp.And,
    exp.Or,
    exp.Paren,
    exp.Literal,
    exp.Order,
    exp.Ordered,
    exp.Group,
    exp.Join,
    exp.Sum,
    exp.Count,
    exp.Min,
    exp.Max,
    exp.Avg,
    exp.Distinct,
    exp.Limit,
    exp.Between,
    exp.In,
    exp.Is,
    exp.Null,
    exp.Not,
}


def check_sql_permission(sql: str) -> str:
    """Allow only explicitly supported analytical SQL."""

    if not isinstance(sql, str) or not sql.strip():
        return "BLOCK"

    if len(sql) > 10000:
        return "BLOCK"

    try:
        statements = sqlglot.parse(sql, read="duckdb")

        if len(statements) != 1:
            return "BLOCK"

        statement = statements[0]

        if not isinstance(statement, exp.Select):
            return "BLOCK"

        if len(list(statement.find_all(exp.Select))) != 1:
            return "BLOCK"

        if not statement.expressions:
            return "BLOCK"

        for node in statement.walk():
            if type(node) not in ALLOWED_NODES:
                return "BLOCK"

            if node.comments:
                return "BLOCK"

        tables = list(statement.find_all(exp.Table))

        if not tables:
            return "BLOCK"

        aliases = {}

        for table in tables:
            if not isinstance(table.this, exp.Identifier):
                return "BLOCK"

            if table.db or table.catalog:
                return "BLOCK"

            name = table.name.lower()

            if name not in APPROVED_TABLES:
                return "BLOCK"

            alias = table.alias_or_name.lower()

            if alias in aliases:
                return "BLOCK"

            aliases[alias] = name

        for column in statement.find_all(exp.Column):

            if column.db or column.catalog:
                return "BLOCK"

            name = column.name.lower()
            qualifier = column.table.lower()

            if qualifier:

                if qualifier not in aliases:
                    return "BLOCK"

                table_name = aliases[qualifier]

                if name != "*" and name not in APPROVED_SCHEMA[table_name]:
                    return "BLOCK"

            else:
                matches = sum(
                    name in APPROVED_SCHEMA[table_name]
                    for table_name in aliases.values()
                )

                if name != "*" and matches != 1:
                    return "BLOCK"

        for join in statement.find_all(exp.Join):

            if join.args.get("on") is None:
                return "BLOCK"

            if join.kind.upper() == "CROSS":
                return "BLOCK"

        for limit in statement.find_all(exp.Limit):

            value = limit.expression

            if not isinstance(value, exp.Literal):
                return "BLOCK"

            if value.is_string or not str(value.this).isdigit():
                return "BLOCK"

            if int(value.this) > 10000:
                return "BLOCK"

        return "ALLOW"

    except (ParseError, ValueError, TypeError, AttributeError):
        return "BLOCK"

    except Exception:
        return "BLOCK"
