
import { useEffect, useState } from "react";
import { LoaderCircle, RefreshCw } from "lucide-react";

import { api } from "./api";
import type { Employee } from "./api";

import Sidebar from "./components/Sidebar";
import type { Page } from "./components/Sidebar";

import Overview from "./pages/Overview";
import MyTasks from "./pages/MyTasks";
import Training from "./pages/Training";
import Equipment from "./pages/Equipment";
import CompanyPolicies from "./pages/CompanyPolicies";
import AIAssistant from "./pages/AIAssistant";

import "./App.css";

export default function App() {
  const [activePage, setActivePage] =
    useState<Page>("overview");

  const [employees, setEmployees] =
    useState<Employee[]>([]);

  const [employeeId, setEmployeeId] =
    useState<number | null>(null);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [retry, setRetry] = useState(0);

  useEffect(() => {
    let cancelled = false;

    setLoading(true);
    setError("");

    api.employees()
      .then((data) => {
        if (!cancelled) {
          setEmployees(data);

          setEmployeeId((previous) =>
            data.some((item) => item.id === previous)
              ? previous
              : data[0]?.id ?? null
          );
        }
      })
      .catch(() => {
        if (!cancelled) {
          setError(
            "Unable to connect to the FlowMate backend."
          );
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
  }, [retry]);

  const employee = employees.find(
    (item) => item.id === employeeId
  );

  function renderPage() {
    if (!employee) return null;

    switch (activePage) {
      case "overview":
        return (
          <Overview
            employee={employee}
            onNavigate={setActivePage}
          />
        );

      case "tasks":
        return (
          <MyTasks
            employee={employee}
            onNavigate={setActivePage}
          />
        );

      case "training":
        return (
          <Training
            employee={employee}
            onNavigate={setActivePage}
          />
        );

      case "equipment":
        return (
          <Equipment
            employee={employee}
            onNavigate={setActivePage}
          />
        );

      case "policies":
        return (
          <CompanyPolicies
            onNavigate={setActivePage}
          />
        );

      case "assistant":
        return <AIAssistant employee={employee} />;
    }
  }

  return (
    <div className="app-shell">
      <Sidebar
        activePage={activePage}
        onNavigate={setActivePage}
        employees={employees}
        selectedEmployee={employee}
        onEmployeeChange={setEmployeeId}
      />

      <main className="main-content">
        {loading ? (
          <div className="workspace-state">
            <LoaderCircle
              size={28}
              className="spinning text-primary"
            />
            <h2>Loading your workspace</h2>
            <p>Connecting to FlowMate...</p>
          </div>
        ) : error ? (
          <div className="workspace-state">
            <h2>Connection unavailable</h2>
            <p>{error}</p>

            <button
              className="button button-primary"
              onClick={() =>
                setRetry((previous) => previous + 1)
              }
            >
              <RefreshCw size={16} />
              Try again
            </button>
          </div>
        ) : !employee ? (
          <div className="workspace-state">
            <h2>No employees found</h2>
            <p>
              Initialize the FlowMate demo database.
            </p>
          </div>
        ) : (
          <div
            className="page-container"
            key={`${employee.id}-${activePage}`}
          >
            {renderPage()}
          </div>
        )}
      </main>
    </div>
  );
}
