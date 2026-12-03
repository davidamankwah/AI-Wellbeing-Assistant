
import { useState, useEffect, useRef } from "react";
import api from "../services/api";
import "./ChatBox.css";

const PARTICIPANT_ID = "P_TEST";
const SESSION_STORAGE_KEY = "wellbeing_chat_session_id";

function getOrCreateSessionId() {
  let sessionId = sessionStorage.getItem(
    SESSION_STORAGE_KEY
  );

  if (!sessionId) {
    sessionId = crypto.randomUUID();

    sessionStorage.setItem(
      SESSION_STORAGE_KEY,
      sessionId
    );
  }

  return sessionId;
}

function ChatBox() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [copiedIndex, setCopiedIndex] = useState(null);

  const messagesEndRef = useRef(null);

  // Automatically scroll to the latest message
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({
      behavior: "smooth",
      block: "end",
    });
  }, [messages, loading]);

  // Start a new conversation and logging session
  function startNewConversation() {
    if (loading) return;

    sessionStorage.setItem(
      SESSION_STORAGE_KEY,
      crypto.randomUUID()
    );

    setMessages([]);
    setInput("");
    setError("");
    setCopiedIndex(null);
  }

  // Copy a message
  async function copyMessage(content, index) {
    try {
      await navigator.clipboard.writeText(content);
      setCopiedIndex(index);
    } catch {
      setError("Unable to copy the message.");
    }
  }

  async function handleSubmit(event) {
    event.preventDefault();

    const message = input.trim();
    if (!message || loading) return;

    setMessages((prev) => [
      ...prev,
      { role: "user", content: message },
    ]);

    setInput("");
    setError("");
    setLoading(true);

    try {
      const sessionId = getOrCreateSessionId();

      const { data } = await api.post("/chat", {
        message,
        participant_id: PARTICIPANT_ID,
        session_id: sessionId,
      });

      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: data.response,
          status: data.status,
          sources: data.sources || [],
        },
      ]);
    } catch (err) {
      console.error(
        "Chat request failed:",
        err.response?.status || "Network error"
      );

      if (
        err.response?.status === 401 ||
        err.response?.status === 403
      ) {
        setError("Please log in again to continue.");
      } else if (err.response?.status === 422) {
        const detail = err.response.data?.detail;

        setError(
          typeof detail === "string"
            ? detail
            : "Your message could not be processed."
        );
      } else {
        setError(
          "Unable to get a response. Please try again."
        );
      }
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="chat-container">

      {/* Chat header */}
      <header className="chat-header">
        <div className="chat-brand">
          <div className="chat-avatar">♡</div>

          <div>
            <h2>Wellbeing Assistant</h2>
            <span>Student wellbeing support</span>
          </div>
        </div>

        <button
          type="button"
          className="new-chat-button"
          onClick={startNewConversation}
          disabled={loading}
          aria-label="Start a new conversation"
        >
          + New chat
        </button>
      </header>

      {/* Conversation area */}
      <div className="chat-messages" aria-live="polite">

        <div className="chat-date">
          {new Date().toLocaleDateString("en-GB", {
            day: "numeric",
            month: "long",
          })}
        </div>

        {/* Welcome message */}
        <div className="message-row assistant">
          <div className="message assistant">
            <p>
              Hello! I'm your wellbeing assistant.
              I'm here to offer support with student
              life, stress, sleep and general wellbeing.
            </p>

            <p>How are you feeling today?</p>
          </div>
        </div>

        {/* Conversation messages */}
        {messages.map((message, index) => (
          <div
            key={index}
            className={`message-row ${message.role}`}
          >
            <div className={`message ${message.role}`}>
              <p>{message.content}</p>

              {message.role === "assistant" &&
                message.sources?.length > 0 && (
                  <div className="chat-sources">
                    <strong>Helpful resources</strong>

                    <ul>
                      {message.sources.map((source) => (
                        <li key={source.id}>
                          {source.url ? (
                            <a
                              href={source.url}
                              target="_blank"
                              rel="noopener noreferrer"
                            >
                              {source.title}
                            </a>
                          ) : (
                            source.title
                          )}

                          <span>
                            {" — "}{source.publisher}
                          </span>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
            </div>

            <button
              type="button"
              className="copy-button"
              onClick={() =>
                copyMessage(message.content, index)
              }
            >
              {copiedIndex === index
                ? "✓ Copied"
                : "▢ Copy"}
            </button>
          </div>
        ))}

        {/* Loading indicator */}
        {loading && (
          <div className="message-row assistant">
            <div className="message assistant loading-message">
              <div className="typing-indicator" aria-hidden="true">
                <span></span>
                <span></span>
                <span></span>
              </div>

              <small role="status">
                Preparing your response...
                This may take a few minutes.
              </small>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Message input area */}
      <footer className="chat-footer">

        {error && (
          <p className="chat-error" role="alert">
            {error}
          </p>
        )}

        <form
          className="chat-input-form"
          onSubmit={handleSubmit}
        >
          <input
            type="text"
            value={input}
            onChange={(event) =>
              setInput(event.target.value)
            }
            placeholder="How are you feeling today?"
            maxLength={2000}
            disabled={loading}
            aria-label="Your message"
          />

          <button
            type="submit"
            className="send-button"
            disabled={loading || !input.trim()}
            aria-label="Send message"
          >
            <svg
              width="25"
              height="25"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              strokeWidth="2"
              strokeLinecap="round"
              strokeLinejoin="round"
              aria-hidden="true"
            >
              <path d="M12 19V5" />
              <path d="m5 12 7-7 7 7" />
            </svg>
          </button>
        </form>

        <p className="chat-disclaimer">
          AI wellbeing support, not a replacement
          for professional mental health care.
        </p>

      </footer>
    </section>
  );
}

export default ChatBox;
