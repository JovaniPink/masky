# Application package

This directory contains the Flask application for the historical Masky
prototype.

## Structure

- `__init__.py` creates the application, initializes Marshmallow and CSRF
  protection, registers page routes, and handles requests from older capture clients.
- `templates/` and `static/` contain the server-rendered interface and browser
  assets.
- `model/` contains the historical model and OpenCV cascade artifacts.
- `predictor.py` preserves the original inference sketch as commented reference
  code; the running application does not load or execute the model.
- `settings.py` and `local_settings.py` contain the prototype configuration.

The files under `api/` are historical stubs rather than registered application
routes. There is no Celery worker or active model-serving pipeline in this
snapshot.

## Prototype walkthrough

`/features` explains the two stages of the original model using the team's diagrams.
Older clients that POST to `/photo_capture` receive HTTP 410 and a JSON object with
a `walkthrough` URL. The handler does not read the request body or write a file.

A historical capture is preserved under `archive/captures/`, outside Flask's
static directory. The Docker build excludes that directory.
