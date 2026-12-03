# PlotX

A web application that currently generates graphs from CSV files.

---

# Features

* User Registration
* User authentication and login
* Graph generation of CSV files
* Viewing of previously generated graphs and filesd

---


# Technologies Used

* Python 3
* Flask and Jinja2
* SQLite
* Pandas
* Matplotlib
* Bootstrap 5
* HTML and CSS
* Werkzeug
* python-dotenv


---

# Getting Started

## Prerequisites

- Python 3.x and pip
- Flask (includes Werkzeug)
- Pandas
- Matplotlib
- python-dotenv
- A `SECRET_KEY` environment variable (or a `.env` file containing `SECRET_KEY`)
- An internet connection to load Bootstrap from its CDN


## Installation

Clone the repository:

```bash
git clone https://github.com/Dhriti-yoda927/plotX
```
Enter the directory:

```bash
cd plotX
```
Run the application:

```bash
py -m flask --app app run
```

---

# Project Structure

```text
plotX/
├── app.py
├── helpers.py
├── requirements.txt
├── users.db
├── .gitignore
├── README.md
├── static/
│   ├── error.png
│   └── favicon.ico
└── templates/
    ├── apology.html
    ├── existing_graphs.html
    ├── graph.html
    ├── graph_menu.html
    ├── history.html
    ├── home.html
    ├── layout.html
    ├── login.html
    └── register.html
```

---

# Future Improvements

I plan to further improve this project by designing an API with an improved design using FASTAPI. I also plan to add more functionalities such as graph generation from mathematical functions , generation of functions from data sets, generation of various graphs from various file formats. I am currently working on its design in the branch plotX-1.0

---

# Contributing

Feedback, suggestions, and improvements are always welcome. If you have an idea to improve the project or discover a bug, feel free to open an issue or submit a pull request.

