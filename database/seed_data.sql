-- ============================================================================
-- Seed Data: Default Categories, Financial Literacy Articles, and Saving Tips
-- ============================================================================

USE smart_finance_db;

-- Default global categories (user_id IS NULL)
INSERT INTO categories (user_id, name, type, color)
SELECT NULL, 'Salary', 'income', '#10B981'
WHERE NOT EXISTS (SELECT 1 FROM categories WHERE user_id IS NULL AND name = 'Salary' AND type = 'income');

INSERT INTO categories (user_id, name, type, color)
SELECT NULL, 'Allowance & Scholarship', 'income', '#06B6D4'
WHERE NOT EXISTS (SELECT 1 FROM categories WHERE user_id IS NULL AND name = 'Allowance & Scholarship' AND type = 'income');

INSERT INTO categories (user_id, name, type, color)
SELECT NULL, 'Freelance & Side Income', 'income', '#3B82F6'
WHERE NOT EXISTS (SELECT 1 FROM categories WHERE user_id IS NULL AND name = 'Freelance & Side Income' AND type = 'income');

INSERT INTO categories (user_id, name, type, color)
SELECT NULL, 'Investments & Interest', 'income', '#8B5CF6'
WHERE NOT EXISTS (SELECT 1 FROM categories WHERE user_id IS NULL AND name = 'Investments & Interest' AND type = 'income');

INSERT INTO categories (user_id, name, type, color)
SELECT NULL, 'Other Income', 'income', '#14B8A6'
WHERE NOT EXISTS (SELECT 1 FROM categories WHERE user_id IS NULL AND name = 'Other Income' AND type = 'income');

INSERT INTO categories (user_id, name, type, color)
SELECT NULL, 'Food & Groceries', 'expense', '#EF4444'
WHERE NOT EXISTS (SELECT 1 FROM categories WHERE user_id IS NULL AND name = 'Food & Groceries' AND type = 'expense');

INSERT INTO categories (user_id, name, type, color)
SELECT NULL, 'Housing & Rent', 'expense', '#F97316'
WHERE NOT EXISTS (SELECT 1 FROM categories WHERE user_id IS NULL AND name = 'Housing & Rent' AND type = 'expense');

INSERT INTO categories (user_id, name, type, color)
SELECT NULL, 'Utilities & Bills', 'expense', '#F59E0B'
WHERE NOT EXISTS (SELECT 1 FROM categories WHERE user_id IS NULL AND name = 'Utilities & Bills' AND type = 'expense');

INSERT INTO categories (user_id, name, type, color)
SELECT NULL, 'Transport & Fuel', 'expense', '#3B82F6'
WHERE NOT EXISTS (SELECT 1 FROM categories WHERE user_id IS NULL AND name = 'Transport & Fuel' AND type = 'expense');

INSERT INTO categories (user_id, name, type, color)
SELECT NULL, 'Education & Books', 'expense', '#8B5CF6'
WHERE NOT EXISTS (SELECT 1 FROM categories WHERE user_id IS NULL AND name = 'Education & Books' AND type = 'expense');

INSERT INTO categories (user_id, name, type, color)
SELECT NULL, 'Healthcare', 'expense', '#EC4899'
WHERE NOT EXISTS (SELECT 1 FROM categories WHERE user_id IS NULL AND name = 'Healthcare' AND type = 'expense');

INSERT INTO categories (user_id, name, type, color)
SELECT NULL, 'Entertainment & Dining', 'expense', '#6366F1'
WHERE NOT EXISTS (SELECT 1 FROM categories WHERE user_id IS NULL AND name = 'Entertainment & Dining' AND type = 'expense');

INSERT INTO categories (user_id, name, type, color)
SELECT NULL, 'Shopping & Personal', 'expense', '#14B8A6'
WHERE NOT EXISTS (SELECT 1 FROM categories WHERE user_id IS NULL AND name = 'Shopping & Personal' AND type = 'expense');

INSERT INTO categories (user_id, name, type, color)
SELECT NULL, 'Family & Miscellaneous', 'expense', '#64748B'
WHERE NOT EXISTS (SELECT 1 FROM categories WHERE user_id IS NULL AND name = 'Family & Miscellaneous' AND type = 'expense');

-- Financial Literacy Educational Articles
INSERT INTO literacy_articles (title, category, audience, read_time, summary, content)
SELECT
  'The 50/30/20 Rule: A Simple Blueprint for Every Household',
  'Budgeting Basics',
  'Salaried & Families',
  '4 min read',
  'Learn how dividing your take-home income into Needs, Wants, and Savings creates instant financial clarity without complicated spreadsheets.',
  'The 50/30/20 rule is one of the easiest budgeting frameworks for beginners.\n\n1. 50% for Needs: Essential expenses you cannot skip—rent, groceries, utility bills, school fees, basic transport, and healthcare.\n2. 30% for Wants: Lifestyle choices such as dining out, subscriptions, hobbies, and non-essential shopping.\n3. 20% for Savings & Debt Repayment: Emergency fund deposits, recurring deposits, mutual funds, or paying down high-interest loans.\n\nHow to apply it today:\nStart by tracking every expense for 30 days in the Transactions page. If Needs exceed 50%, look for fixed costs you can optimize (such as energy usage or commuting plans). Even if you can only save 10% right now, building the habit matters most.'
WHERE NOT EXISTS (SELECT 1 FROM literacy_articles WHERE title = 'The 50/30/20 Rule: A Simple Blueprint for Every Household');

INSERT INTO literacy_articles (title, category, audience, read_time, summary, content)
SELECT
  'Smart Student Budgeting: Stretch Allowances Without Stress',
  'Student Finance',
  'Students',
  '3 min read',
  'Practical strategies for college students managing pocket money, hostel expenses, textbooks, and part-time income.',
  'Managing money as a student builds lifelong independence.\n\n1. Separate Fixed vs. Variable Costs: Pay hostel fees, mess bills, and transit passes first at the start of the month.\n2. Use Weekly Pocket Caps: Divide your remaining discretionary cash by 4 weeks so you do not run out of money in week three.\n3. Buy Used Textbooks & Share Subscriptions: Second-hand books, campus libraries, and student discounts can cut education and digital costs by 40%.\n4. Avoid Impulse Food Delivery: Cooking simple meals or eating at the campus canteen saves thousands every semester.'
WHERE NOT EXISTS (SELECT 1 FROM literacy_articles WHERE title = 'Smart Student Budgeting: Stretch Allowances Without Stress');

INSERT INTO literacy_articles (title, category, audience, read_time, summary, content)
SELECT
  'Building a 3-to-6 Month Emergency Fund Step by Step',
  'Emergency Planning',
  'Everyone',
  '5 min read',
  'Why an emergency buffer protects families from sudden medical bills or job disruptions—and how to build it gradually.',
  'An emergency fund is money set aside strictly for unexpected life events: medical emergencies, urgent home repairs, or temporary job loss.\n\nHow much do you need?\nCalculate your essential monthly expenses (rent, food, bills, EMIs). Multiply that by 3 months (for students/single earners) or 6 months (for families with dependents).\n\nWhere should you keep it?\nKeep it in a safe, easily accessible place such as a dedicated high-yield savings account or sweep-in fixed deposit—not locked in risky investments.\n\nStart small: Create a Savings Goal titled "Emergency Fund" in this app and automate a fixed transfer on payday.'
WHERE NOT EXISTS (SELECT 1 FROM literacy_articles WHERE title = 'Building a 3-to-6 Month Emergency Fund Step by Step');

INSERT INTO literacy_articles (title, category, audience, read_time, summary, content)
SELECT
  'Understanding Compound Interest & Why Starting Early Wins',
  'Saving & Investing',
  'Students & Salaried',
  '4 min read',
  'See how small monthly savings grow exponentially over time when interest earns interest.',
  'Compound interest means you earn returns not only on the money you save, but also on the interest your savings already earned.\n\nExample:\nSaving 2,000 every month at an 8% annual return:\n- Over 5 years: You deposit 1,20,000 and end up with ~1,46,900.\n- Over 15 years: You deposit 3,60,000 and end up with ~6,92,000.\n- Over 25 years: You deposit 6,00,000 and end up with ~19,02,000.\n\nKey takeaway: Time in the market beats trying to save huge amounts late in life. Start early, stay consistent, and review your monthly savings rate.'
WHERE NOT EXISTS (SELECT 1 FROM literacy_articles WHERE title = 'Understanding Compound Interest & Why Starting Early Wins');

INSERT INTO literacy_articles (title, category, audience, read_time, summary, content)
SELECT
  'Avoiding Debt Traps: Credit Cards, BNPL, and Hidden Fees',
  'Debt Management',
  'Citizens & Families',
  '4 min read',
  'Understand minimum payment traps, Buy-Now-Pay-Later habits, and how to stay debt-free.',
  'Easy credit can quietly turn small purchases into long-term stress.\n\n1. Never Pay Only the Minimum Due: Credit card minimum payments mostly cover interest, keeping your principal debt alive for years.\n2. Watch Out for "Zero-Cost" EMIs & BNPL: Splitting small lifestyle purchases into installments makes it easy to overcommit your future salary.\n3. Follow the 24-Hour Pause Rule: Wait 24 hours before buying any non-essential item online.\n4. Use Budget Alerts: Set category limits in the Budgets tab so our 80% warning alert catches overspending early.'
WHERE NOT EXISTS (SELECT 1 FROM literacy_articles WHERE title = 'Avoiding Debt Traps: Credit Cards, BNPL, and Hidden Fees');

INSERT INTO literacy_articles (title, category, audience, read_time, summary, content)
SELECT
  'Family Grocery & Utility Planning Without Sacrificing Comfort',
  'Household Planning',
  'Families',
  '3 min read',
  'Simple weekly meal planning, bulk buying rules, and bill audits that reduce household waste by 15-25%.',
  'Food and utilities are two areas where families can save significantly without feeling deprived.\n\n1. Plan Weekly Meals Before Shopping: Always shop with a written list after checking your pantry to prevent duplicate purchases and food waste.\n2. Track Small Daily Leakages: Tea/snacks outside, unused OTT plans, and phantom electricity loads add up over 12 months.\n3. Review Monthly Reports: Use the Monthly Reports page at the end of every month to spot your top 3 expense categories and set realistic next-month targets.'
WHERE NOT EXISTS (SELECT 1 FROM literacy_articles WHERE title = 'Family Grocery & Utility Planning Without Sacrificing Comfort');

-- Practical Money-Saving Tips
INSERT INTO saving_tips (title, audience, impact_level, tip_text)
SELECT 'Pay Yourself First on Payday', 'Salaried', 'High', 'Transfer 15-20% of your salary or allowance into a separate savings account the very day you receive it, before spending on wants.'
WHERE NOT EXISTS (SELECT 1 FROM saving_tips WHERE title = 'Pay Yourself First on Payday');

INSERT INTO saving_tips (title, audience, impact_level, tip_text)
SELECT 'Apply the 24-Hour Rule for Online Shopping', 'Everyone', 'Quick Win', 'Leave non-essential items in your shopping cart for 24 hours. Most impulse urges fade overnight, saving thousands every year.'
WHERE NOT EXISTS (SELECT 1 FROM saving_tips WHERE title = 'Apply the 24-Hour Rule for Online Shopping');

INSERT INTO saving_tips (title, audience, impact_level, tip_text)
SELECT 'Audit Subscriptions Every 90 Days', 'Students & Salaried', 'Medium', 'Check bank statements for streaming, app, or gym memberships you rarely use and cancel at least one idle subscription.'
WHERE NOT EXISTS (SELECT 1 FROM saving_tips WHERE title = 'Audit Subscriptions Every 90 Days');

INSERT INTO saving_tips (title, audience, impact_level, tip_text)
SELECT 'Pack Lunch & Coffee Twice a Week', 'Students & Salaried', 'High', 'Replacing just two restaurant lunches or cafe visits per week with home-prepared meals can cut monthly food spending by 20-30%.'
WHERE NOT EXISTS (SELECT 1 FROM saving_tips WHERE title = 'Pack Lunch & Coffee Twice a Week');

INSERT INTO saving_tips (title, audience, impact_level, tip_text)
SELECT 'Shop Groceries With a List—Never Hungry', 'Families', 'Medium', 'Planning 5-day meals and buying staples in bulk lowers both grocery bills and kitchen food waste.'
WHERE NOT EXISTS (SELECT 1 FROM saving_tips WHERE title = 'Shop Groceries With a List—Never Hungry');

INSERT INTO saving_tips (title, audience, impact_level, tip_text)
SELECT 'Use Public Transit or Carpool Twice Weekly', 'Students & Citizens', 'Medium', 'Mixing public transport or shared rides into your weekly routine lowers fuel, parking, and maintenance expenses.'
WHERE NOT EXISTS (SELECT 1 FROM saving_tips WHERE title = 'Use Public Transit or Carpool Twice Weekly');

INSERT INTO saving_tips (title, audience, impact_level, tip_text)
SELECT 'Save Windfalls & Cashbacks Automatically', 'Everyone', 'Quick Win', 'Put 75% of bonuses, tax refunds, gifts, or cashback rewards directly into your active Savings Goal.'
WHERE NOT EXISTS (SELECT 1 FROM saving_tips WHERE title = 'Save Windfalls & Cashbacks Automatically');

INSERT INTO saving_tips (title, audience, impact_level, tip_text)
SELECT 'Use Generic Medicines & Preventive Checkups', 'Families', 'High', 'Ask doctors for quality-certified generic alternatives and schedule annual preventive checkups to avoid costly emergency treatments.'
WHERE NOT EXISTS (SELECT 1 FROM saving_tips WHERE title = 'Use Generic Medicines & Preventive Checkups');
