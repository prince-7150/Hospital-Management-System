from flask import Flask, render_templates, request ,redirect , session
def create_app():
    app=Flask(__name__,)
    app.config.from_pyfile('config.py')
    return app

app=create_app()

@app.route("/")

