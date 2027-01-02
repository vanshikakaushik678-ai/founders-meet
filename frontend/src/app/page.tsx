"use client";
import { useState, useEffect, useRef } from "react";
import {
  Compass,
  Search,
  List,
  LayoutGrid,
  ArrowUpRight,
  UserRound,
  UsersRound,
  BriefcaseBusiness,
  MessageSquare,
  Bell,
  ChevronDown,
  Bookmark,
  MapPin,
  UserRoundPlus,
  BadgeCheck,
  Layers,
  Building2,
  ArrowDownUp,
  X,
  Plus,
  Check,
  Send,
  SlidersHorizontal,
  Globe,
  Settings,
  ShieldCheck,
  LayoutDashboard,
  LogOut,
  Flag,
  Info,
  PanelLeftClose,
  PanelLeftOpen,
} from "lucide-react";
import Hero from "../components/Hero";
import Fields from "../components/Fields";
import Admin from "../components/Admin";
import MyBusinesses from "../features/business/MyBusinesses";
import { initial } from "../features/state";
import { Person } from "../features/discovery/data";
import {
  registerUser,
  loginUser,
  getCurrentUser,
  getMyFounderProfile,
  createFounderProfile,
  updateFounderProfile,
  type FounderProfile,
} from "../lib/api";

const nav = [
  ["Discover", Compass],
  ["Opportunities", BriefcaseBusiness],
  ["My Network", UsersRound],
  ["Messages", MessageSquare],
] as const;
const stages = ["Pre-seed", "Seed", "Series A", "Bootstrapped", "Growth"];
const fields = {
  name: "Full name",
  role: "Role",
  company: "Business name",
  city: "City, country",
  industry: "Industry",
  tag: "Specialty",
  stage: stages,
  bio: "About",
};
const key = "founders-meet-india-v1";
const authKey = "founders-meet-auth-token";
export default function App() {
  const [compact, mode] = useState(true),
    [expand, toggle] = useState(false);
  const [s, set] = useState(initial),
    [page, P] = useState("Discover"),
    [modal, M] = useState(""),
    [id, I] = useState("nithin-kamath"),
    [tab, T] = useState("Founders"),
    [q, Q] = useState(""),
    [filters, F] = useState<Record<string, string>>({}),
    [sort, S] = useState("Recommended"),
    [toast, H] = useState(""),
    [chat, C] = useState(""),
    [message, D] = useState(""),
    [ready, R] = useState(false);
  const dialog = useRef<HTMLDialogElement>(null);
  const [closed, setClosed] = useState(false);
  const [authUser, setAuthUser] = useState<{
  id: number;
  full_name: string;
  email: string;
  role: string;
} | null>(null);

const [authToken, setAuthToken] = useState<string | null>(null);
const [founderProfile, setFounderProfile] = useState<FounderProfile | null>(null);
const [profileLoading, setProfileLoading] = useState(false);
  useEffect(() => {
    try {
      const raw = localStorage.getItem(key);
      if (raw) set(JSON.parse(raw));
    } catch {}
    R(true);
    function route() {
      const a = decodeURIComponent(location.hash.slice(1)) || "Discover";
      P(a);
      T(
        a === "My Network"
          ? "Connections"
          : a === "Opportunities"
            ? "Open roles"
            : "Founders",
      );
      M("");
      Q("");
      F({});
      window.scrollTo(0, 0);
    }
    route();
    window.addEventListener("hashchange", route);
    return () => window.removeEventListener("hashchange", route);
  }, []);
  useEffect(() => {
    if (ready)
      try {
        localStorage.setItem(key, JSON.stringify(s));
      } catch {
        H("Browser storage unavailable");
      }
  }, [ready, s]);
  useEffect(() => {
  const token = localStorage.getItem(authKey);

  if (!token) return;

  getCurrentUser(token)
    .then((user) => {
      setAuthToken(token);
      setAuthUser({
        id: user.id,
        full_name: user.full_name,
        email: user.email,
        role: user.role,
      });

      set((old) => ({
        ...old,
        active: true,
        me: {
          ...old.me,
          name: user.full_name,
        },
      }));
    })
    .catch(() => {
      localStorage.removeItem(authKey);
      setAuthToken(null);
      setAuthUser(null);
    });
}, []);
  useEffect(() => {
    if (!authToken) {
      setFounderProfile(null);
      return;
    }

    let cancelled = false;
    setProfileLoading(true);
    getMyFounderProfile(authToken)
      .then((profile) => {
        if (!cancelled) setFounderProfile(profile);
      })
      .catch((error) => {
        // A 404 means this account has not created its Founder profile yet.
        if (!cancelled && !String(error instanceof Error ? error.message : error).toLowerCase().includes("founder profile not found")) {
          H(error instanceof Error ? error.message : "Could not load founder profile");
        }
        if (!cancelled) setFounderProfile(null);
      })
      .finally(() => {
        if (!cancelled) setProfileLoading(false);
      });

    return () => {
      cancelled = true;
    };
  }, [authToken]);
  useEffect(() => {
    if (modal) dialog.current?.showModal();
    else dialog.current?.close();
  }, [modal]);
  useEffect(() => {
    const t = setTimeout(() => H(""), 2400);
    return () => clearTimeout(t);
  }, [toast]);
  useEffect(() => {
    const box = document.querySelector(".history");
    if (box) box.scrollTop = box.scrollHeight;
  }, [chat, s, page]);
  function update(data: Partial<typeof s>, notice = "") {
    set((old) => ({ ...old, ...data }));
    if (notice) H(notice);
  }
  function go(a: string) {
    M("");
    if (a === page) return;
    location.hash = encodeURIComponent(a);
  }
  function open(a: string, i = id) {
    I(i);
    M(a);
  }
  const find = (i: string) => s.people.find((p) => p.id === i) || s.me;
  const p = find(id),
    job = s.jobs.find((j) => j.id === id),
    biz = tab === "Businesses";
  const remove = (a: string[], i: string) => a.filter((x) => x !== i);
  function action(i: string) {
    if (find(i).source) {
      const tracked = s.connected.includes(i);
      return (
        <button
          className="soft"
          title={
            tracked
              ? "Remove from private tracking"
              : "Track this founder locally"
          }
          onClick={() =>
            update(
              {
                connected: tracked
                  ? remove(s.connected, i)
                  : [i, ...s.connected],
              },
              tracked
                ? "Removed from your tracking list"
                : "Added to your private network list",
            )
          }
        >
          {tracked ? <Check /> : <UserRoundPlus />}
          {tracked ? "Tracked" : "Track"}
        </button>
      );
    }
    if (s.connected.includes(i))
      return (
        <button
          className="soft"
          onClick={() => {
            C(i);
            D("");
            go("Messages");
          }}
        >
          <MessageSquare />
          Message
        </button>
      );
    const sent = s.sent.includes(i),
      incoming = s.requests.includes(i);
    return (
      <button
        className="soft"
        onClick={() =>
          incoming
            ? update(
                {
                  requests: remove(s.requests, i),
                  connected: [i, ...s.connected],
                },
                "Connection accepted",
              )
            : update(
                { sent: sent ? remove(s.sent, i) : [i, ...s.sent] },
                sent ? "Request withdrawn" : "Connection request sent in demo",
              )
        }
      >
        {sent ? <Check /> : <UserRoundPlus />}
        {incoming ? "Accept" : sent ? "Pending" : "Connect"}
      </button>
    );
  }
  function avatar(v: Person) {
    return v.pic ? (
      <img className="avatar" src={v.pic} alt="" loading="lazy" />
    ) : (
      <span className="avatar initials" aria-hidden="true">
        {v.name
          .trim()
          .split(/\s+/)
          .slice(0, 2)
          .map((n) => n[0])
          .join("")}
      </span>
    );
  }
  function card(v: Person) {
    const saved = s.saved.includes(v.id);
    return (
      <article className="person" key={v.id}>
        <div className="row top">
          <button
            className="identity"
            onClick={() => open(biz ? "Business" : "Founder", v.id)}
          >
            {biz ? <strong className="logo">{v.company[0]}</strong> : avatar(v)}
            <div>
              <h3>
                {biz ? v.company : v.name}
                {v.source && (
                  <span className="source-check" title="Public source linked">
                    <BadgeCheck
                      className="verified"
                      aria-label="Public source linked"
                    />
                  </span>
                )}
              </h3>
              <span>
                {biz
                  ? s.people.filter((f) => f.company === v.company).length +
                    " founder" +
                    (s.people.filter((f) => f.company === v.company).length ===
                    1
                      ? ""
                      : "s")
                  : v.role + " at " + v.company}
              </span>
            </div>
          </button>
          <button
            aria-label={saved ? "Unsave " + v.name : "Save " + v.name}
            aria-pressed={saved}
            className="save"
            onClick={() =>
              update(
                { saved: saved ? remove(s.saved, v.id) : [v.id, ...s.saved] },
                saved ? "Removed from saved" : "Profile saved",
              )
            }
          >
            <Bookmark fill={saved ? "currentColor" : "none"} />
          </button>
        </div>
        <small>
          <MapPin />
          {v.city}
        </small>
        <p className="bio">{v.bio}</p>
        <div className="sector">
          {v.industry}
          {!v.source && <small>{v.stage}</small>}
        </div>
        <div className="ask">{v.tag}</div>
        <div className="tags">
          {[v.industry, v.stage].filter(Boolean).map((t, k) => (
            <b key={k}>{t}</b>
          ))}
        </div>
        <div className="actions">
          {action(v.id)}
          <button
            className="borderBtn"
            onClick={() => open(biz ? "Business" : "Founder", v.id)}
          >
            View {biz ? "business" : "profile"}
          </button>
          {s.requests.includes(v.id) && (
            <button
              title="Decline request"
              onClick={() =>
                update(
                  { requests: remove(s.requests, v.id) },
                  "Request declined",
                )
              }
            >
              <X />
            </button>
          )}
        </div>
      </article>
    );
  }
  function tabs(items: string[]) {
    return (
      <div className="tabs">
        {items.map((t) => (
          <button
            key={t}
            className={tab === t ? "active" : ""}
            onClick={() => {
              T(t);
              F({});
            }}
          >
            {t === "Founders" ? (
              <UsersRound />
            ) : t === "Businesses" ? (
              <Building2 />
            ) : t === "Saved" ? (
              <Bookmark />
            ) : null}
            {t}
            {t === "Founders" && <sup>{s.people.length}</sup>}
            {t === "Saved" && s.saved.length > 0 && <sup>{s.saved.length}</sup>}
            {t === "Requests" && " (" + s.requests.length + ")"}
          </button>
        ))}
      </div>
    );
  }
  let list = s.people.filter(
    (v) =>
      (tab !== "Saved" || s.saved.includes(v.id)) &&
      [v.name, v.company, v.city, v.industry, v.tag, v.role, v.bio]
        .join(" ")
        .toLowerCase()
        .includes(q.trim().toLowerCase()) &&
      Object.entries(filters).every(
        ([k, a]) => !a || v[k as keyof Person] === a,
      ),
  );
  if (sort === "Name A–Z")
    list.sort((a, b) =>
      (biz ? a.company : a.name).localeCompare(biz ? b.company : b.name),
    );
  if (sort === "Company A–Z")
    list.sort((a, b) => a.company.localeCompare(b.company));
  if (biz)
    list = list.filter(
      (v, i, a) => a.findIndex((x) => x.company === v.company) === i,
    );
  function grid(a: Person[]) {
    return a.length ? (
      <div
        className={compact && page === "Discover" ? "directory" : "grid tiles"}
      >
        {compact && page === "Discover" && (
          <div className="columns">
            <span>{biz ? "Business" : "Founder"}</span>
            <span>Company base</span>
            <span>Industry</span>
            <span>Company focus</span>
            <span />
          </div>
        )}
        {a.map(card)}
      </div>
    ) : (
      <section className="panel">
        <h3>
          {tab === "Saved" && !s.saved.length
            ? "Bookmark a profile to see it here."
            : "No matching profiles"}
        </h3>
        <button
          className="soft"
          onClick={() => {
            F({});
            Q("");
            T("Founders");
            go("Discover");
          }}
        >
          Browse all founders
        </button>
      </section>
    );
  }
  function jobs() {
    return (
      <>
        <div className="heading">
          <h1>Opportunities</h1>
          <button className="primary" onClick={() => open("Post opportunity")}>
            <Plus />
            Post opportunity
          </button>
        </div>
        <p className="notice">
          Practice with fictional listings and local applications. No listed
          founder is advertising these roles.
        </p>
        {tabs(["Open roles", "Applications", "My posts"])}
        <div className="grid">
          {s.jobs
            .filter((j) =>
              tab === "Applications"
                ? s.applications.some((a) => a.job === j.id)
                : tab === "My posts"
                  ? j.id.startsWith("my")
                  : true,
            )
            .map((j) => {
              const a = s.applications.find((a) => a.job === j.id);
              return (
                <article key={j.id}>
                  <h3>{j.title}</h3>
                  <small>
                    {j.company} · {j.location}
                  </small>
                  <p>{j.description}</p>
                  <div className="tags">
                    <b>{j.type}</b>
                    {a && <b>{a.status}</b>}
                  </div>
                  {a && <p>Your pitch — {a.pitch}</p>}
                  {j.id.startsWith("my") ? (
                    <button
                      className="borderBtn"
                      onClick={() => open("Remove post", j.id)}
                    >
                      Remove post
                    </button>
                  ) : a ? (
                    <button
                      className="borderBtn"
                      onClick={() =>
                        update(
                          {
                            applications: s.applications.filter((x) => x !== a),
                          },
                          "Application withdrawn",
                        )
                      }
                    >
                      Withdraw application
                    </button>
                  ) : (
                    <button
                      className="soft"
                      onClick={() => open("Apply", j.id)}
                    >
                      Apply now
                    </button>
                  )}
                </article>
              );
            })}
        </div>
        {tab === "Applications" && !s.applications.length && (
          <p>No applications yet. Explore open roles to apply.</p>
        )}
        {tab === "My posts" && !s.jobs.some((j) => j.id.startsWith("my")) && (
          <p>Your posted opportunities will appear here.</p>
        )}
      </>
    );
  }
  function content() {
    if (!s.active)
      return (
        <section className="panel">
          <h1>Founders Meet</h1>
          <p>Explore the network with a local demo profile.</p>
          <button className="primary" onClick={() => update({ active: true })}>
            Continue as {s.me.name}
          </button>
          <button className="borderBtn" onClick={() => open("Register")}>
            Create account
          </button>
          <button className="soft" onClick={() => open("Login")}>
            Login to your account
          </button>
        </section>
      );
    switch (page) {
      case "Opportunities":
        return jobs();
      case "My Network":
        return (
          <>
            <h1>My Network</h1>
            <p className="notice">
              Your private tracking list. Founders are not notified when you
              track them.
            </p>
            {tabs(["Connections", "Requests", "Sent"])}
            {grid(
              (tab === "Requests"
                ? s.requests
                : tab === "Sent"
                  ? s.sent
                  : s.connected
              ).map(find),
            )}
          </>
        );
      case "Messages":
        return (
          <>
            <h1>Messages &amp; notes</h1>
            <p className="notice">
              Notes on public founders are saved for your own reference. Nothing
              is sent to them.
            </p>
            {!s.connected.length ? (
              <section className="panel">
                <h3>No tracked founders yet</h3>
                <button className="soft" onClick={() => go("Discover")}>
                  Browse founders
                </button>
              </section>
            ) : (
              <section className="chat">
                <aside>
                  {s.connected.map((i) => (
                    <button
                      className={i === chat ? "soft" : ""}
                      key={i}
                      onClick={() => {
                        C(i);
                        D("");
                      }}
                    >
                      {avatar(find(i))}
                      {find(i).name}
                    </button>
                  ))}
                </aside>
                <div className="talk">
                  <h3>
                    {
                      find(s.connected.includes(chat) ? chat : s.connected[0])
                        .name
                    }
                  </h3>
                  <div className="history">
                    {(
                      s.threads[
                        s.connected.includes(chat) ? chat : s.connected[0]
                      ] || []
                    ).map((m, i) => (
                      <p key={i} className="mine">
                        {m}
                      </p>
                    ))}
                  </div>
                  <form
                    className="row"
                    onSubmit={(e) => {
                      e.preventDefault();
                      if (message.trim()) {
                        update({
                          threads: {
                            ...s.threads,
                            [s.connected.includes(chat)
                              ? chat
                              : s.connected[0]]: [
                              ...(s.threads[
                                s.connected.includes(chat)
                                  ? chat
                                  : s.connected[0]
                              ] || []),
                              message.trim(),
                            ],
                          },
                        });
                        D("");
                      }
                    }}
                  >
                    <input
                      aria-label="Message"
                      value={message}
                      onChange={(e) => D(e.target.value)}
                      placeholder="Add a private note…"
                    />
                    <button className="primary" aria-label="Save note">
                      <Send />
                    </button>
                  </form>
                </div>
              </section>
            )}
          </>
        );
      case "Dashboard":
        return (
          <>
            <section className="welcome">
              <h2>Welcome back, {s.me.name}! 👋</h2>
              <p>Let&apos;s turn your ideas into impact.</p>
              <button className="primary" onClick={() => go("Opportunities")}>
                Explore opportunities
              </button>
            </section>
            <div className="grid">
              {[
                ["Tracked founders", s.connected.length, "My Network"],
                ["Applications", s.applications.length, "Opportunities"],
                ["Saved profiles", s.saved.length, "Discover"],
              ].map(([t, n, a]) => (
                <article key={t}>
                  <h1>{n}</h1>
                  <button
                    className="soft"
                    onClick={() => {
                      go(String(a));
                      if (t !== "Tracked founders")
                        setTimeout(
                          () =>
                            T(t === "Applications" ? "Applications" : "Saved"),
                          100,
                        );
                    }}
                  >
                    {t}
                  </button>
                </article>
              ))}
            </div>
            {authToken ? (
              <MyBusinesses token={authToken} notify={H} />
            ) : (
              <button className="primary" onClick={() => open("Create business")}>
                Add a business
              </button>
            )}
          </>
        );
      case "Admin":
        return <Admin />;
      
        
      default:
        return (
          <>
            <Hero
              query={q}
              change={Q}
              industry={filters.industry || ""}
              choose={(industry) => F({ ...filters, industry })}
            />
            <div className="tools">
              {tabs(["Founders", "Businesses", "Saved"])}
              <div className="controls">
                <button
                  className="tune"
                  aria-expanded={expand}
                  onClick={() => toggle(!expand)}
                >
                  <SlidersHorizontal />
                  Filters{Object.values(filters).filter(Boolean).length || ""}
                </button>
                <div className="switch">
                  {(
                    [
                      ["List", List],
                      ["Grid", LayoutGrid],
                    ] as const
                  ).map(([name, Icon]) => (
                    <button
                      key={name}
                      aria-label={name + " view"}
                      aria-pressed={compact === (name === "List")}
                      onClick={() => mode(name === "List")}
                    >
                      <Icon />
                    </button>
                  ))}
                </div>
              </div>
            </div>
            {expand && (
              <div className="filters">
                {(
                  [
                    ["industry", "Industry", Layers],
                    ["city", "Company base", MapPin],
                    ["tag", "Focus", SlidersHorizontal],
                  ] as const
                ).map(([k, title, Icon]) => (
                  <label className="filter" key={k}>
                    <Icon />
                    {filters[k] || title}
                    <ChevronDown />
                    <select
                      aria-label={title}
                      value={filters[k] || ""}
                      onChange={(e) => F({ ...filters, [k]: e.target.value })}
                    >
                      <option value="">
                        All{" "}
                        {k === "city"
                          ? "locations"
                          : k === "tag"
                            ? "focus areas"
                            : "industries"}
                      </option>
                      {Array.from(new Set(s.people.map((v) => v[k])))
                        .sort()
                        .map((v) => (
                          <option key={v}>{v}</option>
                        ))}
                    </select>
                  </label>
                ))}
                {Object.values(filters).some(Boolean) && (
                  <button onClick={() => F({})}>Clear</button>
                )}
                <label className="filter sort">
                  <ArrowDownUp />
                  {sort}
                  <ChevronDown />
                  <select
                    aria-label="Sort"
                    value={sort}
                    onChange={(e) => S(e.target.value)}
                  >
                    {["Recommended", "Name A–Z", "Company A–Z"].map((x) => (
                      <option key={x}>{x}</option>
                    ))}
                  </select>
                </label>
              </div>
            )}
            <div className="directory-note">
              <span>
                {list.length}{" "}
                {biz
                  ? list.length === 1
                    ? "company"
                    : "companies"
                  : tab === "Saved"
                    ? list.length === 1
                      ? "saved profile"
                      : "saved profiles"
                    : list.length === 1
                      ? "founder"
                      : "founders"}
              </span>
              <span>Public profiles · tracking is private</span>
            </div>
            {grid(list)}
          </>
        );
    }
  }
  function popup() {
    switch (modal) {
      case "Account":
        return (
          <div className="menu">
            <h3>{authUser?.full_name || s.me.name}</h3>
            <small>
              {authUser && authToken
                ? `${authUser.email} · ${authUser.role}`
                : "Local demo account"}
            </small>
            {(
              [
                ["Profile", UserRound],
                ["Dashboard", LayoutDashboard],
                ["Verification", ShieldCheck],
                ["Settings", Settings],
                ["Admin", SlidersHorizontal],
                ["About", Info],
              ] as const
            ).map(([a, Icon]) => (
              <button
                key={a}
                onClick={() =>
                  ["Dashboard", "Admin"].includes(a) ? go(a) : open(a)
                }
              >
                <Icon />
                {a}
              </button>
            ))}
            {!(authUser && authToken) && (
              <button onClick={() => open("Login")}>
                <UserRound />
                Login to an account
              </button>
            )}
            <button
              onClick={() => {
                localStorage.removeItem(authKey);
                setAuthToken(null);
                setAuthUser(null);
                M("");
                update({ active: false });
                go("Discover");
                H("Signed out successfully");
              }}
            >
              <LogOut />
              Sign out
            </button>
          </div>
        );
      case "About":
        return (
          <>
            <p>
              Founders Meet connects entrepreneurs with collaborators. Browse
              profiles, save favorites, accept requests to start conversations,
              or apply to a role with a short pitch.
            </p>
            <p>
              The directory contains publicly documented Indian founders and
              company links. It is a curated reference directory. Listed
              founders have not joined or endorsed this platform. Tracking,
              notes and demo applications stay in this browser.
            </p>
          </>
        );
      case "Settings":
        return (
          <>
            <p>
              Your edits, tracking, notes and demo applications are stored
              locally. Use fictional details for demo accounts.
            </p>
            <button className="soft" onClick={() => open("Edit profile")}>
              Edit profile
            </button>
            <button className="borderBtn" onClick={() => open("Reset demo")}>
              Reset demo data
            </button>
          </>
        );
      case "Reset demo":
        return (
          <>
            <p>Delete local changes and restore the public directory?</p>
            <button
              className="primary"
              onClick={() => {
                set(initial);
                C("");
                D("");
                Q("");
                T("Founders");
                F({});
                M("");
                go("Discover");
              }}
            >
              Reset demo
            </button>
          </>
        );
      case "Notifications":
        return (
          <>
            {!s.alerts.length && <p>No new notifications.</p>}
            {s.alerts.map((a, i) => (
              <p key={i}>{a}</p>
            ))}
            <button
              className="soft"
              onClick={() => {
                M("");
                go("My Network");
                setTimeout(() => T("Requests"), 100);
              }}
            >
              See requests
            </button>
          </>
        );
      case "Founder":
      case "Business":
      case "Profile": {
        const a = modal === "Profile" ? s.me : p;
        return (
          <>
            {avatar(a)}
            <h3>{modal === "Business" ? a.company : a.name}</h3>
            <p>
              {a.name} · {a.role} at {a.company}
            </p>
            <small>
              <MapPin />
              {a.city}
            </small>
            <p>{a.bio}</p>
            {a.source && (
              <>
                <p className="public-note">
                  <BadgeCheck className="verified" /> Publicly documented
                  profile · not a registered member
                </p>
                <a
                  className="source-link"
                  target="_blank"
                  rel="noopener noreferrer"
                  href={a.source}
                >
                  View public source <ArrowUpRight />
                </a>
                {a.photoSource && (
                  <a
                    className="photo-credit"
                    target="_blank"
                    rel="noopener noreferrer"
                    href={a.photoSource}
                  >
                    Portrait / illustration source
                  </a>
                )}
                {modal === "Business" && (
                  <div className="cofounders">
                    <h3>Founders in our directory</h3>
                    {s.people
                      .filter((f) => f.company === a.company)
                      .map((f) => (
                        <button
                          className="identity"
                          key={f.id}
                          onClick={() => open("Founder", f.id)}
                        >
                          {avatar(f)}
                          {f.name}
                        </button>
                      ))}
                  </div>
                )}
              </>
            )}
            <div className="tags">
              <b>{a.industry}</b>
              <b>{a.tag}</b>
              {a.stage && <b>{a.stage}</b>}
            </div>
            {a === s.me ? (
              <button className="primary" onClick={() => open("Edit profile")}>
                Edit profile
              </button>
            ) : (
              <>
                {action(a.id)}
                <button onClick={() => open("Report profile")}>
                  <Flag />
                  Report profile
                </button>
              </>
            )}
          </>
        );
      }
      case "Report profile":
        return (
          <Fields
            fields={{ reason: "Reason for report" }}
            action="Submit report"
            submit={(v) => {
              update(
                { reports: [...s.reports, p.name + " — " + v.reason] },
                "Report saved for demo review",
              );
              M("");
            }}
          />
        );
      case "Verification":
        return (
          <>
            <h3>Status · {s.verification}</h3>
            <p>
              Simulate a document review with a sample PDF. Only the status is
              saved. Do not select personal documents.
            </p>
            {!["Approved", "Pending"].includes(s.verification) && (
              <form
                className="stack"
                onSubmit={(e) => {
                  e.preventDefault();
                  update({ verification: "Pending" }, "Demo review requested");
                  M("");
                }}
              >
                <input type="file" accept=".pdf" required />
                <button className="primary">Request demo review</button>
              </form>
            )}
          </>
        );
      case "Register":
        return (
          <form
            className="stack"
            onSubmit={async (e) => {
              e.preventDefault();
              const form = new FormData(e.currentTarget);
              try {
                await registerUser({
                  full_name: String(form.get("full_name") || "").trim(),
                  email: String(form.get("email") || "").trim(),
                  password: String(form.get("password") || ""),
                });
                H("Account created successfully. Please log in.");
                M("Login");
              } catch (error) {
                H(error instanceof Error ? error.message : "Registration failed");
              }
            }}
          >
            <label>
              Full name
              <input
                name="full_name"
                type="text"
                minLength={2}
                maxLength={100}
                autoComplete="name"
                required
              />
            </label>
            <label>
              Email
              <input
                name="email"
                type="email"
                autoComplete="email"
                required
              />
            </label>
            <label>
              Password
              <input
                name="password"
                type="password"
                minLength={8}
                maxLength={128}
                autoComplete="new-password"
                required
              />
            </label>
            <button className="primary" type="submit">
              Create account
            </button>
            <button
              className="borderBtn"
              type="button"
              onClick={() => M("Login")}
            >
              Already have an account? Login
            </button>
          </form>
        );
      case "Login":
        return (
          <form
            className="stack"
            onSubmit={async (e) => {
              e.preventDefault();
              const form = new FormData(e.currentTarget);
              try {
                const result = await loginUser({
                  email: String(form.get("email") || "").trim(),
                  password: String(form.get("password") || ""),
                });
                const user = await getCurrentUser(result.access_token);
                localStorage.setItem(authKey, result.access_token);
                setAuthToken(result.access_token);
                setAuthUser({
                  id: user.id,
                  full_name: user.full_name,
                  email: user.email,
                  role: user.role,
                });
                set((old) => ({
                  ...old,
                  active: true,
                  me: {
                    ...old.me,
                    name: user.full_name,
                  },
                }));
                H("Login successful!");
                M("");
              } catch (error) {
                H(error instanceof Error ? error.message : "Login failed");
              }
            }}
          >
            <label>
              Email
              <input
                name="email"
                type="email"
                autoComplete="email"
                required
              />
            </label>
            <label>
              Password
              <input
                name="password"
                type="password"
                autoComplete="current-password"
                required
              />
            </label>
            <button className="primary" type="submit">
              Login
            </button>
            <button
              className="borderBtn"
              type="button"
              onClick={() => M("Register")}
            >
              Create a new account
            </button>
          </form>
        );
      case "Edit profile":
      case "Create business":
        return (
          <Fields
            fields={fields}
            values={s.me}
            action={
              modal === "Create business" ? "List business" : "Save profile"
            }
            submit={async (v) => {
              if (modal === "Create business") {
                update(
                  {
                    people: [
                      ...s.people,
                      {
                        ...s.me,
                        ...v,
                        id: Date.now().toString(),
                        source: "",
                        photoSource: "",
                      },
                    ],
                  },
                  "Business listed",
                );
                go("Discover");
                M("");
                return;
              }

              update({ me: { ...s.me, ...v }, active: true });

              // Demo profiles remain local. Authenticated profiles are saved to the API.
              if (authToken) {
                try {
                  const payload = {
                    headline: String(v.role ?? "").trim() || null,
                    bio: String(v.bio ?? "").trim() || null,
                    location: String(v.city ?? "").trim() || null,
                  };

                  const savedProfile = founderProfile
                    ? await updateFounderProfile(authToken, payload)
                    : await createFounderProfile(authToken, payload);

                  setFounderProfile(savedProfile);
                  H("Founder profile saved to your account");
                } catch (error) {
                  H(error instanceof Error ? error.message : "Could not save founder profile");
                  return;
                }
              } else {
                H("Demo profile saved in this browser");
              }
              M("");
            }}
          />
        );
      case "Post opportunity":
        return (
          <Fields
            fields={{
              title: "Title",
              company: "Company",
              location: "Location",
              type: [
                "Co-founder",
                "Contract",
                "Full-time",
                "Partnership",
                "Internship",
              ],
              description: "Description",
            }}
            action="Post opportunity"
            submit={(v) => {
              update(
                {
                  jobs: [
                    { ...s.jobs[0], ...v, id: "my" + Date.now() },
                    ...s.jobs,
                  ],
                },
                "Opportunity posted",
              );
              T("My posts");
              M("");
            }}
          />
        );
      case "Remove post":
        return (
          <button
            className="primary"
            onClick={() => {
              update({ jobs: s.jobs.filter((j) => j.id !== id) });
              M("");
            }}
          >
            Confirm removal
          </button>
        );
      case "Apply":
        return (
          <>
            <h3>
              {job?.title} · {job?.company}
            </h3>
            <Fields
              fields={{ pitch: "Why are you a good fit?" }}
              action="Submit demo application"
              submit={(v) => {
                update(
                  {
                    applications: [
                      ...s.applications,
                      { pitch: v.pitch, job: id, status: "Applied" },
                    ],
                  },
                  "Demo application saved",
                );
                M("");
              }}
            />
          </>
        );
    }
  }
  return (
    <>
      <header className={closed ? "sidebar closed" : "sidebar"}>
        <div className="wrap row">
          <button
            className="toggle"
            aria-label={closed ? "Open sidebar" : "Close sidebar"}
            onClick={() => setClosed(!closed)}
          >
            {closed ? <PanelLeftOpen /> : <PanelLeftClose />}
          </button>
          <button className="brand" onClick={() => go("Discover")}>
            <svg viewBox="0 0 36 36" fill="currentColor">
              <path d="M1 32V11L10 2v21zm12 0V12L23 2h13L23 15v8z" />
              <path opacity=".62" d="M25 19h11L25 30z" />
            </svg>
            Founders Meet
          </button>
          {s.active && (
            <>
              <nav>
                {nav.map(([n, Icon]) => (
                  <button
                    key={n}
                    className={page === n ? "active" : ""}
                    onClick={() => {
                      go(n);
                      if (n === "Messages") update({ unread: false });
                    }}
                  >
                    <Icon />
                    {n}
                  </button>
                ))}
              </nav>
              <div className="user">
                <button
                  aria-label="Notifications"
                  className={s.read ? "" : "dot"}
                  onClick={() => {
                    open("Notifications");
                    update({ read: true });
                  }}
                >
                  <Bell />
                </button>
                <button aria-label="Account" onClick={() => open("Account")}>
                  {avatar(s.me)}
                  <ChevronDown />
                </button>
              </div>
            </>
          )}
        </div>
      </header>
      <main className="wrap">
        {content()}
        <footer>
          <button onClick={() => open("About")}>
            <Globe />
            Public directory · Demo interactions stay in this browser
          </button>
        </footer>
      </main>
      <dialog
        ref={dialog}
        onCancel={() => M("")}
        onClick={(e) => {
          if (e.target === dialog.current) M("");
        }}
      >
        <section key={modal}>
          <div className="row">
            <h2>{modal}</h2>
            <button aria-label="Close" onClick={() => M("")}>
              <X />
            </button>
          </div>
          {popup()}
          {toast && <small role="status">{toast}</small>}
        </section>
      </dialog>
      {toast && !modal && (
        <div className="toast" role="status">
          {toast}
        </div>
      )}
    </>
  );
}