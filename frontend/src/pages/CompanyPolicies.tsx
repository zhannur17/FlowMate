
import { useEffect, useState } from "react";
import {
  Search,
  BookOpen,
  Sparkles,
} from "lucide-react";

import { api } from "../api";
import type { Policy } from "../api";
import type { Page } from "../components/Sidebar";

import PageHeader from "../components/PageHeader";

interface CompanyPoliciesProps {
  onNavigate: (page: Page) => void;
}

export default function CompanyPolicies({
  onNavigate,
}: CompanyPoliciesProps) {
  const [policies, setPolicies] = useState<Policy[]>([]);
  const [selectedId, setSelectedId] = useState<number | null>(
    null
  );

  const [search, setSearch] = useState("");
  const [category, setCategory] = useState("All");

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let cancelled = false;

    api.policies()
      .then((data) => {
        if (!cancelled) {
          setPolicies(data);
          setSelectedId(data[0]?.id ?? null);
        }
      })
      .catch(() => {
        if (!cancelled) {
          setError("Unable to load company policies.");
        }
      })
      .finally(() => {
        if (!cancelled) {
          setLoading(false);
        }
      });

    return () => {
      cancelled = true;
    };
  }, []);

  const categories = [
    "All",
    ...new Set(
      policies.map((policy) => policy.category)
    ),
  ];

  const filteredPolicies = policies.filter((policy) => {
    const query = search.trim().toLowerCase();

    const matchesCategory =
      category === "All" ||
      policy.category === category;

    const matchesSearch = [
      policy.title,
      policy.category,
      policy.content,
    ]
      .join(" ")
      .toLowerCase()
      .includes(query);

    return matchesCategory && matchesSearch;
  });

  const selectedPolicy =
    filteredPolicies.find(
      (policy) => policy.id === selectedId
    ) || filteredPolicies[0];

  return (
    <div className="page policies-page">
      <PageHeader
        title="Company Policies"
        subtitle="NovaTech Solutions corporate knowledge base"
        action={
          <div className="search-field">
            <Search size={17} />

            <input
              type="search"
              placeholder="Search policies..."
              aria-label="Search company policies"
              value={search}
              onChange={(event) =>
                setSearch(event.target.value)
              }
            />
          </div>
        }
      />

      {loading && (
        <div className="loading-state">
          Loading company policies...
        </div>
      )}

      {error && (
        <div className="error-state" role="alert">
          {error}
        </div>
      )}

      {!loading && !error && (
        <>
          <div className="category-filters">
            {categories.map((item) => (
              <button
                key={item}
                className={`category-filter ${
                  category === item ? "selected" : ""
                }`}
                onClick={() => setCategory(item)}
              >
                {item}
              </button>
            ))}
          </div>

          <section className="policy-layout">
            <div className="panel policy-list">
              {filteredPolicies.length === 0 ? (
                <div className="empty-state">
                  No matching policies.
                </div>
              ) : (
                filteredPolicies.map((policy) => (
                  <button
                    key={policy.id}
                    className={`policy-item ${
                      selectedPolicy?.id === policy.id
                        ? "selected"
                        : ""
                    }`}
                    onClick={() =>
                      setSelectedId(policy.id)
                    }
                  >
                    <BookOpen size={17} />

                    <div>
                      <strong>{policy.title}</strong>
                      <span>{policy.category}</span>
                    </div>
                  </button>
                ))
              )}
            </div>

            <article className="panel policy-detail">
              {selectedPolicy ? (
                <>
                  <div className="policy-detail-header">
                    <div>
                      <span className="policy-category">
                        {selectedPolicy.category}
                      </span>

                      <h2>{selectedPolicy.title}</h2>
                    </div>

                    <button
                      className="button button-outline"
                      onClick={() =>
                        onNavigate("assistant")
                      }
                    >
                      <Sparkles size={15} />
                      Ask AI
                    </button>
                  </div>

                  <div className="policy-content">
                    {selectedPolicy.content}
                  </div>

                  <div className="policy-footer">
                    <BookOpen size={15} />
                    NovaTech Solutions · Company policy
                  </div>
                </>
              ) : (
                <div className="empty-state">
                  Select a policy to view its content.
                </div>
              )}
            </article>
          </section>
        </>
      )}
    </div>
  );
}
