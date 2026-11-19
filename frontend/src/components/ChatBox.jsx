
import { useState } from "react";
import api from "../services/api";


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
      console.error("Chat request failed:", err);

      if (err.response?.status === 401 ||
          err.response?.status === 403) {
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
      <h2>Wellbeing Assistant</h2>

      <p>
        A supportive AI assistant, not a replacement
        for professional mental health care.
      </p>

      <div className="chat-messages" aria-live="polite">
        {messages.map((message, index) => (
          <div
            key={index}
            className={`message ${message.role}`}
          >
            <strong>
              {message.role === "user"
                ? "You"
                : "Wellbeing Assistant"}
            </strong>

            <p>{message.content}</p>

            {message.role === "assistant" &&
              message.sources?.length > 0 && (
                <div className="chat-sources">
                  <strong>Sources</strong>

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

                        {" — "}{source.publisher}
                      </li>
                    ))}
                  </ul>
                </div>
              )}
          </div>
        ))}

        {loading && (
          <p role="status">
            Generating response... 
            It can take up to a minute or more.
          </p>
        )}
      </div>

      {error && <p role="alert">{error}</p>}

      <form onSubmit={handleSubmit}>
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
          disabled={loading || !input.trim()}
        >
          {loading ? "Please wait..." : "Send"}
        </button>
      </form>
    </section>
  );
}

export default ChatBox;
