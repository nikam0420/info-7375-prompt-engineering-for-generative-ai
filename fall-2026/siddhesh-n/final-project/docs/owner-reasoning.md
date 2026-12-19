# CheckedSQL — Project Owner Reasoning

## 1. Motivation

AI can now write a SQL query in seconds, but that doesn't mean the query is right. What bothers me is that a wrong query often looks perfectly fine. It runs without errors, returns a neat number, and people trust it. I want to build something that stops and asks, "Does this number actually make sense?" before anyone relies on it. For me, the goal isn't to replace analysts but to give them a second pair of eyes.

## 2. Failure prediction

A common one is double counting after a join. Say one order of $100 contains three items. If the AI joins the orders table to the items table and sums the order total, that $100 becomes $300. The SQL is valid, but the answer is wrong. AI can also misread the business meaning, like counting cancelled or refunded orders as revenue, because nobody told it how the company defines "revenue."

## 3. Business impact

People act on numbers. If revenue looks higher than it really is, a company might hire too many people, order too much stock, or spend more on a campaign that isn't working. It can go the other way too, and a good product might get cut because the report made it look weak. Beyond the money, there's trust. Once a team finds one badly wrong report, they start doubting all the others.

## 4. Independent verification

I'd start by making sure I understand the question and how the metric is defined. Then I'd read the query, paying close attention to the joins, filters, date ranges, and null values. Next, I'd compare row counts before and after each join, and work out a small sample by hand to see if it matches. Finally, I'd compare the result with a trusted source, such as a finance report or last month's figures. If something suddenly jumped 40%, I'd want to know why before believing it.

## 5. Responsibility

I'd refuse if I couldn't explain where the number came from. I'd also say no if the metric definition was unclear, the data was incomplete, or the result didn't match a trusted source and nobody knew why. I'd be even stricter when the report affects money, customers, or people's jobs. A deadline wouldn't change my mind, because I'd rather deliver a report late than deliver a wrong one. AI can write the query, but the person who approves it is still responsible.
Recorded: 2026-12-17 16:26:31 EST
