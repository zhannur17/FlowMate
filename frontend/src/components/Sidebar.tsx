
import {
  LayoutDashboard,
  ListChecks,
  CalendarDays,
  Laptop,
  BookOpen,
  Sparkles,
  Workflow,
  ChevronsUpDown,
} from "lucide-react";

import type { Employee } from "../api";

export type Page =
  | "overview"
  | "tasks"
  | "training"
  | "equipment"
  | "policies"
  | "assistant";

interface SidebarProps {
  activePage: Page;
  onNavigate: (page: Page) => void;
  employees: Employee[];
  selectedEmployee: Employee | undefined;
  onEmployeeChange: (id: number) => void;
}

const navigation = [
  { id: "overview", label: "Overview", icon: LayoutDashboard },
  { id: "tasks", label: "My Tasks", icon: ListChecks },
  { id: "training", label: "Training", icon: CalendarDays },
  { id: "equipment", label: "Equipment", icon: Laptop },
  { id: "policies", label: "Company Policies", icon: BookOpen },
  { id: "assistant", label: "AI Assistant", icon: Sparkles },
] as const;

export default function Sidebar({
  activePage,
  onNavigate,
  employees,
  selectedEmployee,
  onEmployeeChange,
}: SidebarProps) {
  const initials = selectedEmployee?.name
    .split(" ")
    .map((part) => part[0])
    .slice(0, 2)
    .join("") || "FM";

  return (
    <aside className="sidebar">
      <div className="sidebar-brand">
        <div className="brand-icon">
          <Workflow size={21} />
        </div>

        <div>
          <div className="brand-name">FlowMate</div>
          <div className="brand-company">
            NovaTech Solutions
          </div>
        </div>
      </div>

      <nav className="sidebar-nav" aria-label="Main navigation">
        {navigation.map(({ id, label, icon: Icon }) => (
          <button
            key={id}
            className={`nav-item ${
              activePage === id ? "active" : ""
            }`}
            aria-current={activePage === id ? "page" : undefined}
            onClick={() => onNavigate(id)}
          >
            <Icon size={19} strokeWidth={1.7} />
            <span>{label}</span>
          </button>
        ))}
      </nav>

      <div className="sidebar-footer">
        <div className="employee-selector">
          <div className="employee-avatar">
            {initials}
          </div>

          <div className="employee-info">
            <strong>
              {selectedEmployee?.name || "Select employee"}
            </strong>
            <span>{selectedEmployee?.role || "Demo workspace"}</span>
          </div>

          <ChevronsUpDown size={15} />

          <select
            aria-label="Switch employee"
            value={selectedEmployee?.id ?? ""}
            onChange={(event) =>
              onEmployeeChange(Number(event.target.value))
            }
            disabled={!employees.length}
          >
            <option value="" disabled>
              Select employee
            </option>

            {employees.map((employee) => (
              <option key={employee.id} value={employee.id}>
                {employee.name} — {employee.role}
              </option>
            ))}
          </select>
        </div>
      </div>
    </aside>
  );
}
