import React, { useState, useEffect } from "react";
import { createRoot } from "react-dom/client";
import {
  ScanSearch,
  ArrowRight,
  LogOut,
  Upload,
  Plus,
  Trash2,
  FileText,
  BriefcaseBusiness,
  MessagesSquare,
  X,
  ChartNoAxesColumn,
} from "lucide-react";
import "./style.css";

function Brand() {
  return (
    <strong className="brand">
      <ScanSearch />
      CareerLens
    </strong>
  );
}
function Tags({ items, kind = "" }) {
  return (
    <div className="tags">
      {items.map((s) => (
        <span key={s} className={kind}>
          {s}
        </span>
      ))}
      {!items.length && <small>None detected</small>}
    </div>
  );
}
function Ring({ score }) {
  return (
    <div className="ring" style={{ "--angle": (score || 0) * 3.6 + "deg" }}>
      <b>{score == null ? "N/A" : score + "%"}</b>
    </div>
  );
}
const sample = {
  title: "Python Developer",
  description:
    "Required: Python, SQL, FastAPI, Git. 2 years of experience. Preferred: Docker, AWS.",
};
function App() {
  const [token, setToken] = useState(""),
    [signup, setSignup] = useState(true),
    [error, fail] = useState(""),
    [busy, lock] = useState(false);
  const [data, setData] = useState({ resumes: [], jobs: [] }),
    [rid, select] = useState(0),
    [rows, rank] = useState([]),
    [jid, focus] = useState(0);
  const [modal, open] = useState(""),
    [prep, practice] = useState(null),
    [draft, edit] = useState({ title: "", description: "" });
  const cv = data.resumes.find((r) => r.id === rid),
    job = rows.find((r) => r.id === jid) || rows[0];
  async function api(path, body, method) {
    const file = body instanceof FormData;
    const res = await fetch("/api/v1/" + path, {
      method: method || (body ? "POST" : "GET"),
      headers: {
        Authorization: "Bearer " + token,
        ...(!file ? { "Content-Type": "application/json" } : {}),
      },
      body: file ? body : JSON.stringify(body),
    });
    if (res.status === 401 && token) setToken("");
    if (!res.ok) {
      const detail = (await res.json().catch(() => ({}))).detail;
      throw Error(
        typeof detail === "string"
          ? detail
          : detail?.[0]?.msg ||
              "Request failed. Check server logs and model settings.",
      );
    }
    return res.json();
  }
  async function run(fn) {
    lock(true);
    fail("");
    try {
      await fn();
    } catch (e) {
      fail(e.message);
    } finally {
      lock(false);
    }
  }
  async function refresh(id = rid) {
    const state = await api("workspace");
    setData(state);
    const key = state.resumes.some((r) => r.id === id)
      ? id
      : state.resumes[0]?.id || 0;
    select(key);
    rank([]);
    focus(0);
    if (key) rank(await api("resumes/" + key + "/recommendations"));
  }
  useEffect(() => {
    if (token) run(() => refresh());
  }, [token]);
  const alert = error && <p role="alert">{error}</p>;
  const launch = (name) => {
    fail("");
    open(name);
  };
  if (!token)
    return (
      <main className="login">
        <section className="hero">
          <Brand />
          <div>
            <small>PERSONAL CAREER WORKSPACE</small>
            <h1>
              Find your fit.
              <br />
              <em>Build your skills.</em>
            </h1>
            <p>
              Compare your resume with job descriptions and practice questions
              tailored to each role.
            </p>
          </div>
          <div className="example">
            <Ring score={84} />
            <div>
              <small>EXAMPLE MATCH</small>
              <h3>Python Developer</h3>
              <Tags items={["Python", "SQL", "FastAPI"]} />
            </div>
          </div>
        </section>
        <section className="formside">
          <form
            onSubmit={(e) => {
              e.preventDefault();
              const fields = Object.fromEntries(new FormData(e.currentTarget));
              run(async () =>
                setToken(
                  (await api(signup ? "register" : "login", fields))
                    .access_token,
                ),
              );
            }}
          >
            <h2>{signup ? "Create your account" : "Welcome back"}</h2>
            <p>
              {signup
                ? "Start with a resume and a role you like."
                : "Sign in to see your saved matches."}
            </p>
            <label>
              Email address
              <input
                required
                type="email"
                name="email"
                placeholder="you@example.com"
              />
            </label>
            <label>
              Password
              <input
                required
                minLength={10}
                maxLength={128}
                name="password"
                type="password"
                placeholder="At least 10 characters"
              />
            </label>
            {alert}
            <button disabled={busy}>
              {signup ? "Create account" : "Sign in"} <ArrowRight />
            </button>
            <button
              className="link"
              type="button"
              onClick={() => {
                setSignup(!signup);
                fail("");
              }}
            >
              {signup
                ? "Already registered? Sign in"
                : "New here? Create account"}
            </button>
          </form>
        </section>
      </main>
    );
  function remove(kind, id) {
    if (confirm("Permanently delete this document?"))
      run(async () => {
        await api("documents/" + kind + "/" + id, undefined, "DELETE");
        await refresh();
      });
  }
  return (
    <>
      <header>
        <Brand />
        <button className="plain" onClick={() => location.reload()}>
          <LogOut />
          Sign out
        </button>
      </header>
      <main className="page" aria-busy={busy}>
        <div className="bar">
          <div>
            <small>WORKSPACE</small>
            <h2>Job matches</h2>
          </div>
          <div className="actions">
            <button className="plain" onClick={() => launch("Upload resume")}>
              <Upload />
              Upload resume
            </button>
            <button onClick={() => launch("Add job")}>
              <Plus />
              Add job
            </button>
          </div>
        </div>
        {!modal && alert}
        {busy && <p>Working…</p>}
        <section className="card cv">
          <div className="bar">
            <div className="actions">
              <FileText />
              {cv ? (
                <select
                  aria-label="Resume"
                  value={rid}
                  onChange={(e) => run(() => refresh(+e.target.value))}
                >
                  {data.resumes.map((r) => (
                    <option key={r.id} value={r.id}>
                      {r.title}
                    </option>
                  ))}
                </select>
              ) : (
                <b>Upload a PDF or DOCX to begin</b>
              )}
            </div>
            {cv && (
              <button
                className="icon"
                aria-label="Delete resume"
                onClick={() => remove("resumes", rid)}
              >
                <Trash2 />
              </button>
            )}
          </div>
          {cv && <Tags items={cv.features.skills} />}
        </section>
        <div className="grid">
          <section className="card">
            <h3>
              <BriefcaseBusiness />
              Saved jobs · {data.jobs.length}
            </h3>
            {rows.map((r) => (
              <button
                key={r.id}
                className={"row " + (job.id === r.id ? "selected" : "")}
                onClick={() => focus(r.id)}
              >
                {r.title}
                <b>{r.score == null ? "N/A" : r.score + "%"}</b>
              </button>
            ))}
            {!rows.length && (
              <p>
                {data.jobs.length
                  ? "Upload a resume to rank saved roles."
                  : "Add a job description to see how it matches."}
              </p>
            )}
            {!cv &&
              data.jobs.map((j) => (
                <div key={j.id} className="bar">
                  {j.title}
                  <button
                    className="icon"
                    aria-label="Delete job"
                    onClick={() => remove("jobs", j.id)}
                  >
                    <Trash2 />
                  </button>
                </div>
              ))}
          </section>
          <section className="card">
            {!job ? (
              <div className="empty">
                <ChartNoAxesColumn size={44} />
                <h3>Match breakdown</h3>
                <p>
                  Compare skills, review evidence and prepare for your interview
                  here.
                </p>
              </div>
            ) : (
              <>
                <div className="bar">
                  <h3>{job.title}</h3>
                  <button
                    className="icon"
                    aria-label="Delete job"
                    onClick={() => remove("jobs", job.id)}
                  >
                    <Trash2 />
                  </button>
                </div>
                <div className="overview">
                  <Ring score={job.score} />
                  <div>
                    <b>
                      {job.score == null
                        ? "No scorable criteria"
                        : "Resume match"}
                    </b>
                    <p>
                      {job.weight_coverage}% of total weight assessed{" "}
                      {job.method && "· " + job.method}
                    </p>
                    {!!job.uncertain.length && (
                      <p>Unknown · {job.uncertain.join(", ")}</p>
                    )}
                  </div>
                </div>
                <h4>Matched skills</h4>
                <Tags items={job.matched} />
                <h4>Missing required skills</h4>
                <Tags items={job.missing} kind="gap" />
                <h4>Missing preferred skills</h4>
                <Tags items={job.missing_preferred} kind="gap" />
                <details>
                  <summary>Evidence and scoring</summary>
                  {Object.entries(job.evidence).map(([k, v]) => (
                    <p key={k}>
                      <b>{k}</b> · {v}
                    </p>
                  ))}
                  {Object.entries(job.components).map(([k, v]) => (
                    <p key={k}>
                      {k} · {Math.round(v * 100)}% match ·{" "}
                      {Math.round(job.effective_weights[k] * 100)}% weight
                    </p>
                  ))}
                </details>
                <button
                  onClick={() =>
                    run(async () => {
                      practice(
                        await api("resumes/" + rid + "/interview/" + job.id),
                      );
                      launch("Interview practice");
                    })
                  }
                >
                  <MessagesSquare />
                  Practice interview
                </button>
              </>
            )}
          </section>
        </div>
      </main>
      {modal && (
        <div className="shade">
          <section role="dialog" aria-modal="true" className="card dialog">
            <div className="bar">
              <h3>{modal}</h3>
              <button
                aria-label="Close"
                className="icon"
                onClick={() => launch("")}
              >
                <X />
              </button>
            </div>
            {alert}
            {modal === "Upload resume" ? (
              <form
                onSubmit={(e) => {
                  e.preventDefault();
                  const body = new FormData(e.currentTarget);
                  run(async () => {
                    const r = await api("resumes", body);
                    open("");
                    await refresh(r.id);
                  });
                }}
              >
                <label>
                  Text PDF or DOCX · up to 5 MB
                  <input type="file" name="file" required accept=".docx,.pdf" />
                </label>
                <p>Extracted text is stored in your local database.</p>
                <button disabled={busy}>Analyze resume</button>
              </form>
            ) : modal === "Add job" ? (
              <form
                onSubmit={(e) => {
                  e.preventDefault();
                  run(async () => {
                    const j = await api("jobs", draft);
                    open("");
                    edit({ title: "", description: "" });
                    await refresh();
                    focus(j.id);
                  });
                }}
              >
                <label>
                  Job title
                  <input
                    required
                    maxLength={150}
                    value={draft.title}
                    onChange={(e) => edit({ ...draft, title: e.target.value })}
                  />
                </label>
                <label>
                  Job description
                  <textarea
                    required
                    rows="7"
                    maxLength={20000}
                    value={draft.description}
                    onChange={(e) =>
                      edit({ ...draft, description: e.target.value })
                    }
                  />
                </label>
                <div className="bar">
                  <button
                    className="plain"
                    type="button"
                    onClick={() => edit(sample)}
                  >
                    Use example
                  </button>
                  <button disabled={busy}>Save job</button>
                </div>
              </form>
            ) : (
              <>
                <p>
                  {job.title} · {prep.method}
                </p>
                {prep.questions.map((q, i) => (
                  <article key={i}>
                    <h4>
                      {i + 1}. {q.question}
                    </h4>
                    <details>
                      <summary>Show answer tips</summary>
                      <p>{q.hint}</p>
                    </details>
                  </article>
                ))}
              </>
            )}
          </section>
        </div>
      )}
    </>
  );
}
createRoot(document.getElementById("root")).render(<App />);
