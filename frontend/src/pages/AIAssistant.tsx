
import {
  useEffect,
  useRef,
  useState,
} from "react";

import type { FormEvent } from "react";

import {
  Sparkles,
  ArrowUp,
  BookOpen,
  Terminal,
  LoaderCircle,
  MessageSquarePlus,
  AlertCircle,
} from "lucide-react";

import ReactMarkdown from "react-markdown";

import { api } from "../api";

import type {
  Employee,
  ToolCall,
} from "../api";

import PageHeader from "../components/PageHeader";
import ActionConfirmation from "../components/ActionConfirmation";
import type { PendingAction } from "../api";

interface AssistantProps {
  employee: Employee;
}

interface Message {
  id: string;
  role: "user" | "assistant";
  content: string;
  tools?: ToolCall[];
  action?: PendingAction | null;
}

interface PolicySource {
  id: number;
  title: string;
  content: string;
  similarity: number;
}

const suggestions = [
  "What is my onboarding progress?",
  "What tasks should I complete next?",
  "How many vacation days do I have?",
  "Show my training schedule.",
];

function getPolicySources(
  tools: ToolCall[] = []
): PolicySource[] {
  const sources = new Map<number, PolicySource>();

  for (const tool of tools) {
    if (tool.tool !== "search_company_policies") {
      continue;
    }

    const policies = tool.result.policies;

    if (!Array.isArray(policies)) {
      continue;
    }

    for (const policy of policies) {
      if (
        typeof policy.id === "number" &&
        typeof policy.title === "string"
      ) {
        sources.set(policy.id, policy as PolicySource);
      }
    }
  }

  return [...sources.values()];
}

export default function AIAssistant({
  employee,
}: AssistantProps) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const bottomRef = useRef<HTMLDivElement>(null);
  const requestVersion = useRef(0);
  const busyRef = useRef(false);

  useEffect(() => {
    requestVersion.current += 1;
    busyRef.current = false;

    setMessages([]);
    setInput("");
    setError("");
    setLoading(false);

    return () => {
      requestVersion.current += 1;
      busyRef.current = false;
    };
  }, [employee.id]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({
      behavior: "smooth",
      block: "end",
    });
  }, [messages, loading]);

  async function sendMessage(text: string) {
    const message = text.trim();

    if (!message || busyRef.current) return;

    const version = requestVersion.current;
    busyRef.current = true;

    setMessages((previous) => [
      ...previous,
      {
        id: crypto.randomUUID(),
        role: "user",
        content: message,
      },
    ]);

    setInput("");
    setError("");
    setLoading(true);

    try {
      const response = await api.chat(
        employee.id,
        message
      );

      if (version !== requestVersion.current) return;

      setMessages((previous) => [
        ...previous,
        {
          id: crypto.randomUUID(),
          role: "assistant",
          content:
            response.answer ||
            "No response was received.",
          tools: response.tools_used,
          action: response.pending_action,
        },
      ]);
    } catch {
      if (version === requestVersion.current) {
        setError(
          "Unable to connect to FlowMate. Check your backend and Gemini connection."
        );
      }
    } finally {
      if (version === requestVersion.current) {
        busyRef.current = false;
        setLoading(false);
      }
    }
  }
function updateAction(updatedAction: PendingAction) {
  setMessages((previous) =>
    previous.map((message) =>
      message.action?.id === updatedAction.id
        ? {
            ...message,
            action: updatedAction,
          }
        : message
    )
  );
}
  function handleSubmit(event: FormEvent) {
    event.preventDefault();
    void sendMessage(input);
  }

  function clearConversation() {
    requestVersion.current += 1;
    busyRef.current = false;

    setMessages([]);
    setError("");
    setInput("");
    setLoading(false);
  }

  return (
    <div className="page assistant-page">
      <PageHeader
        title="FlowMate AI Assistant"
        subtitle={`Personalized onboarding help for ${employee.name} · NovaTech Solutions`}
        action={
          <button
            className="button button-outline"
            onClick={clearConversation}
          >
            <MessageSquarePlus size={16} />
            New chat
          </button>
        }
      />

      <div className="assistant-workspace">
        <div className="chat-scroll">
          {messages.length === 0 && (
            <div className="chat-welcome">
              <div className="assistant-logo">
                <Sparkles size={30} />
              </div>

              <h2>
                How can I help you,{" "}
                {employee.name.split(" ")[0]}?
              </h2>

              <p>
                Ask about company policies, onboarding
                tasks, training, or equipment.
              </p>

              <div className="suggestion-grid">
                {suggestions.map((suggestion) => (
                  <button
                    key={suggestion}
                    className="suggestion-button"
                    disabled={loading}
                    onClick={() =>
                      void sendMessage(suggestion)
                    }
                  >
                    {suggestion}
                  </button>
                ))}
              </div>
            </div>
          )}

          <div
            className="message-list"
            aria-live="polite"
          >
            {messages.map((message) => {
              const sources = getPolicySources(
                message.tools
              );

              return (
                <div
                  key={message.id}
                  className={`chat-message ${message.role}`}
                >
                  {message.role === "assistant" && (
                    <div className="message-author">
                      <span className="message-icon">
                        <Sparkles size={16} />
                      </span>
                      <strong>FlowMate</strong>
                    </div>
                  )}

                  <div className="message-content">
                    <ReactMarkdown>
                      {message.content}
                    </ReactMarkdown>
                  </div>
{message.action && (
  <ActionConfirmation
    action={message.action}
    employeeName={employee.name}
    onUpdate={updateAction}
  />
)}
                  {sources.length > 0 && (
                    <div className="message-sources">
                      <span className="source-label">
                        Retrieved policies
                      </span>

                      <div className="source-list">
                        {sources.map((source) => (
                          <details
                            key={source.id}
                            className="source-details"
                          >
                            <summary>
                              <BookOpen size={13} />
                              {source.title}
                            </summary>

                            <div className="source-content">
                              <p>{source.content}</p>

                              <span>
                                Semantic similarity:{" "}
                                {typeof source.similarity ===
                                "number"
                                  ? source.similarity.toFixed(4)
                                  : "N/A"}
                              </span>
                            </div>
                          </details>
                        ))}
                      </div>
                    </div>
                  )}

                  {!!message.tools?.length && (
                    <details className="tool-details">
                      <summary>
                        <Terminal size={15} />
                        View MCP execution details (
                        {message.tools.length} tools)
                      </summary>

                      {message.tools.map(
                        (tool, index) => (
                          <div
                            className="tool-execution"
                            key={index}
                          >
                            <strong>{tool.tool}</strong>

                            <pre>
                              {JSON.stringify(
                                {
                                  arguments: tool.arguments,
                                  result: tool.result,
                                },
                                null,
                                2
                              )}
                            </pre>
                          </div>
                        )
                      )}
                    </details>
                  )}
                </div>
              );
            })}
          </div>

          {loading && (
            <div className="assistant-loading">
              <LoaderCircle
                size={18}
                className="spinning"
              />
              FlowMate is working on your request...
            </div>
          )}

          {error && (
            <div className="error-state" role="alert">
              <AlertCircle size={17} />
              {error}
            </div>
          )}

          <div ref={bottomRef} />
        </div>

        <div className="chat-composer">
          <form
            className="chat-input"
            onSubmit={handleSubmit}
          >
            <textarea
              rows={2}
              maxLength={4000}
              value={input}
              aria-label="Message FlowMate"
              placeholder="Ask FlowMate about policies, tasks, training, or equipment..."
              onChange={(event) =>
                setInput(event.target.value)
              }
              onKeyDown={(event) => {
                if (
                  event.key === "Enter" &&
                  !event.shiftKey &&
                  !event.nativeEvent.isComposing
                ) {
                  event.preventDefault();
                  void sendMessage(input);
                }
              }}
            />

            <button
              type="submit"
              className="button button-primary"
              disabled={!input.trim() || loading}
            >
              {loading ? (
                <LoaderCircle
                  size={17}
                  className="spinning"
                />
              ) : (
                <>
                  Send
                  <ArrowUp size={16} />
                </>
              )}
            </button>
          </form>

          <p className="chat-disclaimer">
            Powered by Gemini, MCP and semantic search.
            Verify important information in company
            policies.
          </p>
        </div>
      </div>
    </div>
  );
}
