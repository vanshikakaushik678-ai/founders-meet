import { Search, X } from "lucide-react";

const sectors = ["Fintech", "E-commerce", "Edtech", "Space technology"];
type Props = {
  query: string;
  change: (query: string) => void;
  industry: string;
  choose: (industry: string) => void;
};

export default function Hero({ query, change, industry, choose }: Props) {
  return (
    <section
      className="directory-intro"
      aria-label="Explore the Indian founder directory"
    >
      <div className="intro-copy">
        <h1>Discover India’s founders</h1>
        <p>Find the people behind Indian startups and businesses.</p>
      </div>
      <div className="intro-search">
        <label className="lookup directory-search">
          <Search aria-hidden="true" />
          <input
            aria-label="Search directory"
            type="search"
            value={query}
            onChange={(event) => change(event.target.value)}
            placeholder="Search founders, companies or sectors"
          />
          {query && (
            <button
              type="button"
              className="clear-search"
              aria-label="Clear search"
              onClick={() => change("")}
            >
              <X />
            </button>
          )}
        </label>
        <div className="quick-sectors" aria-label="Popular industry filters">
          <span>Browse</span>
          {sectors.map((sector) => (
            <button
              key={sector}
              type="button"
              aria-pressed={industry === sector}
              onClick={() => choose(industry === sector ? "" : sector)}
            >
              {sector}
            </button>
          ))}
        </div>
      </div>
    </section>
  );
}
