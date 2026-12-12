
import { useEffect, useState } from "react";

import {
  Laptop,
  Monitor,
  Keyboard,
  Headphones,
  Mouse,
  Package,
  Sparkles,
} from "lucide-react";

import { api } from "../api";

import type {
  Employee,
  Equipment as EquipmentItem,
} from "../api";

import type { Page } from "../components/Sidebar";

import PageHeader from "../components/PageHeader";
import StatusBadge from "../components/StatusBadge";

interface EquipmentProps {
  employee: Employee;
  onNavigate: (page: Page) => void;
}

function EquipmentIcon({ name }: { name: string }) {
  const value = name.toLowerCase();

  if (value.includes("laptop")) {
    return <Laptop size={18} />;
  }

  if (value.includes("monitor")) {
    return <Monitor size={18} />;
  }

  if (value.includes("keyboard")) {
    return <Keyboard size={18} />;
  }

  if (
    value.includes("headset") ||
    value.includes("headphone")
  ) {
    return <Headphones size={18} />;
  }

  if (value.includes("mouse")) {
    return <Mouse size={18} />;
  }

  return <Package size={18} />;
}

export default function Equipment({
  employee,
  onNavigate,
}: EquipmentProps) {
  const [requests, setRequests] =
    useState<EquipmentItem[]>([]);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let cancelled = false;

    setLoading(true);
    setError("");
    setRequests([]);

    api.equipment(employee.id)
      .then((data) => {
        if (!cancelled) {
          setRequests(data.equipment_requests);
        }
      })
      .catch(() => {
        if (!cancelled) {
          setError("Unable to load equipment requests.");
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
  }, [employee.id]);

  return (
    <div className="page equipment-page">
      <PageHeader
        title="Equipment"
        subtitle={`Hardware and workstation requests for ${employee.name}`}
        action={
          <button
            className="button button-outline"
            onClick={() => onNavigate("assistant")}
          >
            <Sparkles size={16} />
            Request via AI
          </button>
        }
      />

      {loading && (
        <div className="loading-state">
          Loading equipment requests...
        </div>
      )}

      {error && (
        <div className="error-state" role="alert">
          {error}
        </div>
      )}

      {!loading && !error && (
        <section className="panel table-container">
          {requests.length === 0 ? (
            <div className="empty-state">
              No equipment requests yet.
            </div>
          ) : (
            <table className="equipment-table">
              <thead>
                <tr>
                  <th>Equipment</th>
                  <th>Reason</th>
                  <th>Status</th>
                </tr>
              </thead>

              <tbody>
                {requests.map((request) => (
                  <tr key={request.id}>
                    <td>
                      <div className="equipment-name">
                        <span className="equipment-icon">
                          <EquipmentIcon
                            name={request.equipment}
                          />
                        </span>

                        <strong>{request.equipment}</strong>
                      </div>
                    </td>

                    <td className="muted-text">
                      {request.reason}
                    </td>

                    <td>
                      <StatusBadge status={request.status} />
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </section>
      )}
    </div>
  );
}
