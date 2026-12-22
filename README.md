Compound Interest & FX Calculator
Video Demo: <[URL HERE](https://youtu.be/W3WcnmY9C3g)>

What it is:

This is a compound interest calculator for people who like investing and want to calculate the return depending on the interest rate, the amount they put in each month and the projection time. I also thought it could be a good page to leave on Google, so people can use it whenever they want to do their calculations. I identified a common problem with compound interest calculators: they are always in dollars, which makes those of us who live in other countries do extra calculations to get the projection in our local currency. This calculator lets you choose the currency and also shows a comparison in USD.

How to run it:
Install the libraries the project uses: pip install -r requirements.txt
If finance_calc.db is not in the folder, create it with the schema: sqlite3 finance_calc.db < schema.sql (if the .db file is included, this step is not needed).
Run flask run in the project folder and open the page.

When the page opens you will see an initial chart, because the page is designed that way. In the form you can choose the currency, the initial deposit, the contribution and how often you would deposit it, the years, the expected interest rate and the compound frequency. When you click "Calculate Growth" the page updates. You can also give your plan a name and save it. Below the chart you get a year-by-year breakdown with what you contributed, the balance you would have and how much of it is interest. The page needs internet so the API can show the exchange rate and so the chart (and Bootstrap) can load.

Files

app.py runs the server. There I import the things I need for the project to work and connect everything. It includes the dictionary of currencies the application handles; I decided which ones to include because, in my opinion, they are the most used (I already had a sketch with the currencies I wanted). I also added the exchange rate, with which I get the comparison in dollars and in the selected local currency, plus a fallback in case the API fails. Many things in this application need internet to work, like the chart too. It also includes calculate_growth, where the compound interest options are used month by month (initial deposit, years, rate, etc.): it basically does the mathematical calculation and returns the annual summary. I had a problem with a bug there and I was able to solve it (explained below). I also decided that contributions are added at the start of the month, not at the end like other calculators, so the results can differ from calculators like NerdWallet, which inspired me: since the money is added at the start of the month, each contribution earns one extra month of interest. In the main route I put default values so there is a chart as soon as the page opens, and the POST that receives the user's data. If the user changes the number boxes to text with inspect, or types things that don't exist, the server checks the data again and, if it is invalid, it shows a red warning and doesn't calculate or save anything. That is something Professor David taught me. It also has the "Save Plan" option, in case the user wants to create several investment plans, which are saved in SQLite, and a delete option to remove the plans saved in the database.

templates/index.html has all the information visible to the user. It already came with some Bootstrap designs, but I improved it a bit with CSS. It has the top bar with the name that shows what the page does, the form column where the user enters the data, and the right column with the investment summary, the comparison in USD and the growth chart. It also shows the plans the user saved with SQLite. The styles.css and script.js files are included there, plus Chart.js.

static/script.js brings the chart to life. There are the labels the chart uses to show the data, a small color design so it has the same style as the page, and the data the user's calculation sends to the chart.

static/styles.css was created with help from Gemini to structure and refine the styles for the project. I asked it for a font-family similar to NerdWallet's, and I created a design similar to that page (it was my reference and I think it is a minimalist, good style). It has the design for the cards and the hovers that add life to the page, plus some details so the page looks better.

finance_calc.db is where the database is saved, with the SQLite table that holds the investment plans, which are shown on screen. schema.sql is a file I created because I don't know if submit50 uploads the .db or ignores it. If it ignores it, schema.sql is there so the professor can use it to create the database for the program. If submit50 does upload the .db, it is not necessary.

requirements.txt keeps the external libraries the program needs, so they can all be installed at once on another computer where the program will be viewed.

Design decisions:

The bug in the interest calculation. When I used the first calculate_growth, the one I built with Gemini's help, the amounts didn't match other calculators when I chose quarterly or annual compounding. The code only applied the interest when it was time to compound (every 3 or 12 months), and it did it over the whole balance. So the interest of a deposit was calculated as a full period no matter if the money was deposited in January or in December. For example, a deposit of 100 in December, with annual compounding at 12%, ended at 112.00 (a full year of interest) when it should earn just one month (100.95). Now the app calculates an equivalent monthly rate and applies it every month, so each contribution only earns interest for the months it was invested. I solved this formula with Claude's support, because it was a difficult calculation for me.

How the formula works. The line is monthly_rate = (1 + r / n) ** (n / 12) - 1, where r is the annual rate as a decimal and n is how many times a year it compounds. (1 + r/n)^n is how much the money grows in a full year. To know how much it grows in one month, you take the 12th root of that factor, which is (1 + r/n)^(n/12), and subtract 1. For 7% compounded quarterly it gives 0.5800% per month, and applying it 12 times gives exactly 7.1859% per year.

Contributions at the start of the month. I decided to leave the contribution at the start of the month because I think it is better to calculate the interest that way. At least that is how I normally make my investments. The difference with other pages is not big, and it depends on how one wants it to appear.

Validating on the server and the new_ variables. The HTML already has required, min and max, but the user can bypass them, so the server checks again. First I read the form data into temporary variables (new_initial, new_years, and so on). Only if all the checks pass, I copy them to the real variables. If I assigned them one by one and one failed, the program would mix values the user typed with default values, show a calculation nobody asked for, and "Save Plan" would save that plan. It is the same idea as credit_copy in the Credit problem.

The fallback exchange rate warning. I thought the warning was important because the person can see the error in the exchange rate if they calculate with the real-time one, and they might feel the page is not good. It is also better to tell the person so they are fully certain about what is happening, and for the credibility of the page.

No users. For now it is a basic page to calculate interest and that's it. If I later decide to use it as a lead generator, I would create users so the client can enter their email, but for now it didn't seem necessary.

Testing:

I tested invalid data by changing the HTML with inspect to put text where numbers should go, and by typing amounts outside a realistic range and a maximum number of years. I tested saving a plan with an error and deleting a plan. I also compared the results with NerdWallet.

Limitations:
The saved plans have no users, so anyone can see and delete everyone's plans. It is something I can fix in the future when I try to make the page commercial.
If the user makes an error, the form goes back to the default values and loses what they typed.
The USD value of a saved plan is calculated at that moment and is not updated later. If it was saved with a fallback rate, it keeps that approximate number.
The fallback rates are fixed and approximate.
There are only seven currencies.
It needs internet for the exchange rate, Bootstrap and Chart.js.
Contributions enter at the start of the month, so the numbers are slightly higher than NerdWallet's. With 10,000 initial, 200 per month, 5 years and 7%, my app gives 28,578.36 and NerdWallet gives 28,494.83.
It is an educational tool: it doesn't include taxes, fees or inflation, and it is not financial advice.
If the user presses Enter in the plan name, the browser activates "Calculate Growth" and not "Save Plan".

Future ideas

I think this could be a good project to monetize, by adding Google Ads that people see when they enter. It could also be a good option to get leads: if I start some kind of finance course (which is something I like), I could get a good base of people interested in the topic with this page, adding an option to download a PDF file with their investment projection that would be sent to their email, and capture the email there. I see several options that can be done with this page, and I will surely try to keep working on the project in the future.

AI use:

I used AI tools for this project, as the final project allows, and I cite them here and in the comments of the code.

Gemini guided me while I built the first versions of app.py and index.html. We went step by step, route by route, and it gave me hints about what to write and, in some parts, code, and from there I started modifying things and correcting errors. I had already made a sketch of the currency list I wanted to use, and a sketch of the HTML, which Gemini helped me polish and check. It also helped me structure the CSS.
Claude reviewed the code with me. I found the bug in the interest calculation and Claude explained the monthly equivalent rate formula, and I wrote that line and rewrote the interest logic in the loop myself. Claude guided the server-side validation: I wrote the try/except and the first checks, and Claude provided the remaining checks and the lines that copy the validated values. Claude also helped me with the updated exchange rate function with the fallback warning, the HTML for that warning and for the error message, it provided me the schema.sql content (taken from my own table), and explained how to load Chart.js and pass the data with tojson. For script.js, Claude gave me the structure of the first constant; I wrote the rest of the datasets and the colors. Claude also helped me find mistakes (indentation, using int for the years, and a syntax error in the chart options) and explained them.
Google AI mode gave me a basic explanation and base code to create a chart with Chart.js, which I then corrected and adapted to what my page needed. I also checked the exchange rate API in the ExchangeRate-API documentation.
What I also did myself: I found the bug and checked the fix with hand calculations and NerdWallet, I decided to add contributions at the start of the month and which currencies to include, I wrote the main pieces of the validation, the chart data and colors, I created the schema.sql file, I tested the project, and I wrote the comments and this README. The comments in Spanish are mine; Spanish is my native language (I am from Colombia) and English has been a little hard for me, but I'm learning. I think I had a hard time with the front-end, but I do like back-end as I discovered during the CS50! It was an amazing course, Thanks a lot for it and I will be doing more CS50s!
