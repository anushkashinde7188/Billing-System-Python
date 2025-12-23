# Web application structure directories
web_app/
├── app.py                 # Main Flask application
├── config.py             # Configuration settings
├── routes/               # Route definitions
│   ├── __init__.py
│   ├── main.py          # Main routes
│   ├── billing.py       # Billing routes
│   └── api.py           # API endpoints
├── templates/           # HTML templates
│   ├── base.html
│   ├── index.html
│   ├── billing.html
│   └── components/
├── static/             # CSS, JS, images
│   ├── css/
│   ├── js/
│   └── images/
└── utils/              # Utility functions
    ├── __init__.py
    └── helpers.py