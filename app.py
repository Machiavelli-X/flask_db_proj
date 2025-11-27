from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import secrets

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)   # secure secret key

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///todo.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class Todo(db.Model):
    sno = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    desc = db.Column(db.String(500), nullable=False)
    date_created = db.Column(db.DateTime, default=db.func.current_timestamp())

    def __repr__(self) -> str:
        return f"{self.sno} - {self.title}"


@app.route("/", methods=['GET','POST'])
def hello_world():
    if request.method == 'POST':
        
        title = request.form.get('title', "")
        desc = request.form.get('desc', "")

        if not title.strip():
            flash("Title cannot be empty!", "danger")
            return redirect(url_for("hello_world"))

        if not desc.strip():
            flash("Description cannot be empty!", "danger")
            return redirect(url_for("hello_world"))

        todo = Todo(title=title.strip(), desc=desc.strip())
        db.session.add(todo)
        db.session.commit()

        flash("Todo added successfully!", "success")
        return redirect(url_for("hello_world"))

    allTodo = Todo.query.all()
    return render_template('index.html', allTodo=allTodo)


@app.route("/update/<int:sno>", methods=["GET", "POST"])
def update(sno):
    todo = Todo.query.filter_by(sno=sno).first_or_404()

    if request.method == "POST":
        
        title = request.form.get('title', "")
        desc = request.form.get('desc', "")

        if not title.strip():
            flash("Title cannot be empty!", "danger")
            return redirect(url_for("update", sno=sno))

        if not desc.strip():
            flash("Description cannot be empty!", "danger")
            return redirect(url_for("update", sno=sno))

        todo.title = title.strip()
        todo.desc = desc.strip()
        db.session.commit()

        flash("Todo updated successfully!", "success")
        return redirect(url_for("hello_world"))

    return render_template('update.html', todo=todo)


@app.route("/delete/<int:sno>")
def delete(sno):
    todo = Todo.query.filter_by(sno=sno).first_or_404()
    db.session.delete(todo)
    db.session.commit()
    flash("Todo deleted successfully!", "success")
    return redirect(url_for("hello_world"))


if __name__ == "__main__":
    with app.app_context():
        db.create_all()

    app.run(debug=True, port=8000)
