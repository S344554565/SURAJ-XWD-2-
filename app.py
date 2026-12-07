import os
from datetime import datetime
from flask import Flask, request, redirect, render_template_string
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///cases.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)


class Case(db.Model):
    __tablename__ = "case"
    id = db.Column(db.Integer, primary_key=True)
    platform_url = db.Column(db.String(500), nullable=False)
    target_name = db.Column(db.String(200), nullable=False)
    fake_handle = db.Column(db.String(200))
    evidence_url = db.Column(db.String(500))
    status = db.Column(db.String(50), default="filed")
    notes = db.Column(db.Text, default="")
    created = db.Column(db.DateTime, default=datetime.utcnow)
    last_update = db.Column(db.DateTime, default=datetime.utcnow)


with app.app_context():
    db.create_all()


TEMPLATE = """
<!doctype html><html><head><title>Impersonation Case Tracker</title>
<style>
 body{font-family:system-ui;max-width:900px;margin:2rem auto;padding:0 1rem}
 table{width:100%;border-collapse:collapse;margin-top:1rem}
 th,td{padding:.5rem;border-bottom:1px solid #ddd;text-align:left;font-size:.9rem}
 .badge{padding:2px 8px;border-radius:4px;font-size:.75rem;color:#fff}
 .filed{background:#2563eb}.escalated{background:#d97706}
 .resolved{background:#16a34a}.rejected{background:#6b7280}
 form{margin-top:1rem;padding:1rem;background:#f8f8f8;border-radius:8px}
 input,textarea,select{width:100%;padding:.5rem;margin:.25rem 0;box-sizing:border-box}
 button{padding:.5rem 1rem;background:#111;color:#fff;border:0;border-radius:4px;cursor:pointer}
 a{color:#2563eb}
</style></head><body>
<h1>Impersonation Case Tracker</h1>
<p>Track legitimate impersonation reports you've filed with Meta. Keep evidence links handy for follow-ups.</p>

<form method="POST" action="/add">
  <input name="target_name" placeholder="Your real account name" required>
  <input name="platform_url" placeholder="URL of the fake profile" required>
  <input name="fake_handle" placeholder="Fake account handle">
  <input name="evidence_url" placeholder="Evidence link (screenshot / archive.org)">
  <textarea name="notes" placeholder="Notes (what was reported, reference #, timeline)"></textarea>
  <select name="status">
    <option value="filed">filed</option><option value="escalated">escalated</option>
    <option value="resolved">resolved</option><option value="rejected">rejected</option>
  </select>
  <button type="submit">Add case</button>
</form>

<table>
<tr><th>Created</th><th>Fake URL</th><th>Handle</th><th>Evidence</th><th>Status</th><th>Notes</th></tr>
{% for c in cases %}
<tr>
  <td>{{ c.created.strftime('%Y-%m-%d') }}</td>
  <td><a href="{{ c.platform_url }}" target="_blank" rel="noopener">{{ c.platform_url[:40] }}</a></td>
  <td>{{ c.fake_handle or '' }}</td>
  <td>{% if c.evidence_url %}<a href="{{ c.evidence_url }}" target="_blank" rel="noopener">link</a>{% endif %}</td>
  <td><span class="badge {{ c.status }}">{{ c.status }}</span></td>
  <td>{{ c.notes or '' }}</td>
</tr>
{% endfor %}
</table>
</body></html>
"""


@app.route("/")
def index():
    cases = Case.query.order_by(Case.created.desc()).all()
    return render_template_string(TEMPLATE, cases=cases)


@app.route("/add", methods=["POST"])
def add():
    c = Case(
        platform_url=request.form["platform_url"],
        target_name=request.form["target_name"],
        fake_handle=request.form.get("fake_handle", ""),
        evidence_url=request.form.get("evidence_url", ""),
        status=request.form["status"],
        notes=request.form.get("notes", ""),
    )
    db.session.add(c)
    db.session.commit()
    return redirect("/")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
