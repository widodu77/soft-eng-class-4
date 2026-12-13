# Meal ordering project

Walid Ajbar and Arthur De Leusse

## What is in this archive

- software_design_description.pdf is our design document.
- integration_test_specification.md has our test cases and their results.
- meal_project has the application. app.py starts it, the routes folder has the HTTP routes, the business folder our four components and the storage folder the supplied data access file.
- meal_project/tests has the tests, grouped by topic in four files, with their shared setup in helpers.py.

## Starting the application

You need Python 3.10 or newer. Open a terminal in the meal_project folder, then run:

```
python -m pip install -r requirements.txt
python app.py
```

The customer page is at http://127.0.0.1:5000 and the restaurant page at http://127.0.0.1:5000/restaurant. Press Ctrl+C to stop. Orders and menu changes are kept in memory, so they are lost when it stops.

The promotion is off by default. To try it in the browser, set promotion_active to True at the top of pricing.py and start the application again. Put it back to False afterwards, since the tests expect it to be off at the start.

## Running the tests

From the same folder, without starting the application:

```
python -m unittest discover -s tests -b -v
```

To run only one test, add -k and its ID from the test specification, for example:

```
python -m unittest discover -s tests -b -v -k I05
```

To run only one file, use -p and its name instead, for example:

```
python -m unittest discover -s tests -b -v -p test_promotion.py
```
