"use client";
import { useState } from "react";
import "./Admin.css";

type Status = "Active" | "Restricted" | "Suspended";
type Check = "Verified" | "Pending" | "Rejected";
type User = { id: number; name: string; email: string; business: string; check: Check; status: Status };
type Report = { id: number; userId: number; reason: string };

// Fictional sample data. Replace with API calls when the backend is ready.
const names = ["Aarav Demo", "Diya Sample", "Kabir Test", "Meera Example", "Rohan Mock", "Sana Trial", "Vivaan Demo", "Isha Sample"];
const sample: User[] = names.map((name, i) => ({
  id: i + 1,
  name,
  email: name.split(" ")[0].toLowerCase() + "@example.com",
  business: "Demo Venture " + (i + 1),
  check: i % 3 === 0 ? "Pending" : "Verified",
  status: "Active",
}));
const sampleReports: Report[] = [
  { id: 1, userId: 2, reason: "Spam messages" },
  { id: 2, userId: 5, reason: "Misleading opportunity post" },
];
const tabs = ["Overview", "Users", "Verification", "Reports"];
const size = 5;

export default function Admin() {
  const [tab, setTab] = useState("Overview");
  const [users, setUsers] = useState(sample);
  const [reports, setReports] = useState(sampleReports);
  const [query, setQuery] = useState("");
  const [page, setPage] = useState(1);
  const [log, setLog] = useState<string[]>([]);
  const [unread, setUnread] = useState(0);
  const [panel, setPanel] = useState(false);

  function record(text: string) {
    setLog((old) => [text, ...old]);
    setUnread((n) => n + 1);
  }
  function change(user: User, data: Partial<User>) {
    setUsers((old) => old.map((u) => (u.id === user.id ? { ...u, ...data } : u)));
    record(user.name + ": " + Object.values(data).join(", "));
  }
  function close(report: Report, text: string) {
    setReports((old) => old.filter((r) => r.id !== report.id));
    record(text);
  }

  const found = users.filter((u) =>
    (u.name + u.email + u.business).toLowerCase().includes(query.trim().toLowerCase()),
  );
  const pages = Math.max(1, Math.ceil(found.length / size));
  const pending = users.filter((u) => u.check === "Pending");
  const stats = [
    ["Total users", users.length],
    ["Verified founders", users.filter((u) => u.check === "Verified").length],
    ["Pending verification", pending.length],
    ["Suspended", users.filter((u) => u.status === "Suspended").length],
    ["Open reports", reports.length],
  ];

  return (
    <div className="admin">
      <div className="admin-head">
        <h2>Admin dashboard</h2>
        <button className="borderBtn" onClick={() => { setPanel(!panel); setUnread(0); }}>
          Activity{unread ? " (" + unread + ")" : ""}
        </button>
      </div>
      {panel && (
        <div className="admin-box">
          {log.length ? log.map((t, i) => <p key={i}>{t}</p>) : <p>No admin activity yet.</p>}
        </div>
      )}
      <div className="admin-tabs">
        {tabs.map((t) => (
          <button key={t} aria-pressed={tab === t} onClick={() => setTab(t)}>{t}</button>
        ))}
      </div>

      {tab === "Overview" && (
        <div className="admin-stats">
          {stats.map(([label, value]) => (
            <div className="admin-box" key={label}>
              <span>{label}</span>
              <strong>{value}</strong>
            </div>
          ))}
        </div>
      )}

      {tab === "Users" && (
        <div className="admin-box">
          <input aria-label="Search users" placeholder="Search users…" value={query}
            onChange={(e) => { setQuery(e.target.value); setPage(1); }} />
          <div className="admin-scroll">
            <table>
              <thead>
                <tr><th>User</th><th>Business</th><th>Verification</th><th>Account status</th></tr>
              </thead>
              <tbody>
                {found.slice((page - 1) * size, page * size).map((u) => (
                  <tr key={u.id}>
                    <td>{u.name}<br /><small>{u.email}</small></td>
                    <td>{u.business}</td>
                    <td>{u.check}</td>
                    <td>
                      <select aria-label={"Status of " + u.name} value={u.status}
                        onChange={(e) => change(u, { status: e.target.value as Status })}>
                        <option>Active</option>
                        <option>Restricted</option>
                        <option>Suspended</option>
                      </select>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          {!found.length && <p>No users found.</p>}
          <div className="admin-pages">
            <button className="borderBtn" disabled={page === 1} onClick={() => setPage(page - 1)}>Previous</button>
            <span>{page} of {pages}</span>
            <button className="borderBtn" disabled={page === pages} onClick={() => setPage(page + 1)}>Next</button>
          </div>
        </div>
      )}

      {tab === "Verification" && (
        <div className="admin-box">
          {!pending.length && <p>No pending requests.</p>}
          {pending.map((u) => (
            <div className="admin-row" key={u.id}>
              <span>{u.name} · {u.business}</span>
              <button className="primary" onClick={() => change(u, { check: "Verified" })}>Approve</button>
              <button className="borderBtn" onClick={() => change(u, { check: "Rejected" })}>Reject</button>
            </div>
          ))}
        </div>
      )}

      {tab === "Reports" && (
        <div className="admin-box">
          {!reports.length && <p>No open reports.</p>}
          {reports.map((r) => {
            const u = users.find((x) => x.id === r.userId)!;
            return (
              <div className="admin-row" key={r.id}>
                <span>{u.name}: {r.reason}</span>
                <button className="borderBtn" onClick={() => close(r, "Report dismissed: " + u.name)}>Dismiss</button>
                <button className="primary" onClick={() => { change(u, { status: "Suspended" }); close(r, "Report resolved: " + u.name); }}>
                  Suspend user
                </button>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}