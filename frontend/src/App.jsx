import { useState, useEffect } from "react";
import { Send, Bot, User, FileUp, Globe, Plus } from "lucide-react";
import "./App.css";
import ReactMarkdown from "react-markdown";
function App() {
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState(() => {
  try {
    return JSON.parse(localStorage.getItem("ragas2_chat_history") || "[]");
  } catch {
    return [];
  }
});
  const [loading, setLoading] = useState(false);
const [uploading, setUploading] = useState(false);
const [documents, setDocuments] = useState([]);
const [showDocuments, setShowDocuments] = useState(false);
const [websiteUrl, setWebsiteUrl] = useState("");
const [chatHistory, setChatHistory] = useState(() => {
  return JSON.parse(localStorage.getItem("ragas2_chats") || "[]");
});

const [activeChatId, setActiveChatId] = useState(
  () => localStorage.getItem("ragas2_active_chat") || crypto.randomUUID()
);
  useEffect(() => {
    localStorage.setItem("ragas2_chat_history", JSON.stringify(messages));
  }, [messages]);
useEffect(() => {
  if (!activeChatId) return;

  setChatHistory((prev) => {
    const firstQuestion = messages.find(
      (msg) => msg.role === "user"
    );

    const existing = prev.find(
      (chat) => chat.id === activeChatId
    );

    const updatedChat = {
      id: activeChatId,
      title: firstQuestion
        ? firstQuestion.text.slice(0, 30)
        : "New Chat",
      messages: messages,
    };

    const updated = existing
      ? prev.map((chat) =>
          chat.id === activeChatId ? updatedChat : chat
        )
      : [updatedChat, ...prev];

    localStorage.setItem("ragas2_chats", JSON.stringify(updated));
    return updated;
  });

  localStorage.setItem("ragas2_active_chat", activeChatId);
}, [messages, activeChatId]);

  const uploadFile = async (file) => {
  if (!file) return;

  const formData = new FormData();
  formData.append("file", file);

  setUploading(true);

  try {
    const response = await fetch("http://127.0.0.1:8000/upload", {
      method: "POST",
      body: formData,
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Upload failed");
    }

    setMessages((prev) => [
      ...prev,
      {
        role: "bot",
        text: `✅ ${data.message}\n\nFile: ${data.filename}\nChunks: ${data.total_chunks}`,
      },
    ]);
  } catch (error) {
    alert("Upload error: " + error.message);
  } finally {
    setUploading(false);
  }
};

const uploadWebsite = async () => {
  if (!websiteUrl.trim()) return;

  setUploading(true);

  try {
    const response = await fetch("http://127.0.0.1:8000/upload-website", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ url: websiteUrl }),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Website upload failed");
    }

    setMessages((prev) => [
      ...prev,
      {
        role: "bot",
        text: `✅ ${data.message}\n\nWebsite: ${data.website}\nChunks: ${data.total_chunks}`,
      },
    ]);

    setWebsiteUrl("");
  } catch (error) {
    alert("Website error: " + error.message);
  } finally {
    setUploading(false);
  }
};
const sendMessage = async () => {
    if (!question.trim() || loading) return;

    const userQuestion = question;

    setMessages((prev) => [
      ...prev,
      { role: "user", text: userQuestion },
    ]);

    setQuestion("");
    setLoading(true);

    try {
      const response = await fetch("http://127.0.0.1:8000/chat", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ question: userQuestion }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Something went wrong");
      }

      setMessages((prev) => [
        ...prev,
        {
          role: "bot",
          text: data.answer,
          sources: data.sources || [],
        },
      ]);
    } catch (error) {
      setMessages((prev) => [
        ...prev,
        { role: "bot", text: "Error: " + error.message },
      ]);
    } finally {
      setLoading(false);
    }
  };
const fetchDocuments = async () => {
  try {
    const response = await fetch("http://127.0.0.1:8000/documents");
    const data = await response.json();
    setDocuments(data.documents || []);
  } catch (error) {
    console.error("Error fetching documents:", error);
  }
};

const deleteDocument = async (name) => {
  if (!window.confirm(`Delete ${name}?`)) return;

  try {
    const response = await fetch(
      `http://127.0.0.1:8000/documents/${encodeURIComponent(name)}`,
      { method: "DELETE" }
    );

    if (!response.ok) {
      throw new Error("Could not delete document");
    }

    await fetchDocuments();
    alert("Document deleted successfully!");
  } catch (error) {
    alert(error.message);
  }
};
  return (
    <div className="app">
      <aside className="sidebar">
        <h2>✦ RAGAS2</h2>

        <button className="new-chat" onClick={() => setMessages([])}>
          <Plus size={18} /> New Chat
<button
  className="new-chat"
  onClick={() => {
    setShowDocuments(!showDocuments);
    fetchDocuments();
  }}
>
  📁 Manage Documents
</button>
        </button>
{showDocuments && (
  <div className="document-list">
    <h4>Uploaded Documents</h4>

    {documents.length === 0 ? (
      <p>No documents found</p>
    ) : (
      documents.map((doc) => (
        <div key={doc.name} className="document-item">
          <span>{doc.name} ({doc.chunks} chunks)</span>
          <button onClick={() => deleteDocument(doc.name)}>
            Delete
          </button>
        </div>
      ))
    )}
  </div>
)}
        <div className="sidebar-bottom">
          <p>AI Powered Document Assistant</p>
          <span>Version 1.0.0</span>
        </div>
      </aside>

      <main className="main">
        <header className="topbar">
          <h3>RAGAS2 Assistant</h3>
          <span className="status">● Online</span>
        </header>

        <section className="chat-area">
          {messages.length === 0 ? (
            <div className="welcome">
              <div className="welcome-icon">
                <Bot size={38} />
              </div>

              <h1>Welcome to RAGAS2</h1>

              <p>
                Your intelligent AI assistant for documents and websites.
                Ask questions and get context-based answers.
              </p>

              <div className="features">
                <div>📄 Document Based Answers</div>
                <div>🌐 Website Knowledge</div>
                <div>🤖 AI Powered Chat</div>
              </div>
            </div>
          ) : (
            messages.map((message, index) => (
              <div className={`message ${message.role}`} key={index}>
                <div className="avatar">
                  {message.role === "user" ? <User /> : <Bot />}
                </div>

                <div className="message-content">
                  <strong>
                    {message.role === "user" ? "You" : "RAGAS2"}
                  </strong>

                  <div className="markdown-content">
  <ReactMarkdown>{message.text}</ReactMarkdown>
</div>

                  {message.sources?.length > 0 && (
                    <div className="sources">
                      <b>Sources:</b>
                      {message.sources.map((source, i) => (
                        <div key={i}>{source}</div>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            ))
          )}

          {loading && <div className="loading">RAGAS2 is thinking...</div>}
        </section>

        <footer className="input-area">
<div className="upload-tools">
  <label className="upload-button">
    <FileUp size={18} />
    {uploading ? "Uploading..." : "Upload Document"}
    <input
      type="file"
      accept=".pdf,.docx,.txt"
      hidden
      disabled={uploading}
      onChange={(e) => {
        uploadFile(e.target.files[0]);
        e.target.value = "";
      }}
    />
  </label>

  <div className="website-upload">
    <Globe size={18} />
    <input
      type="url"
      placeholder="Enter website URL..."
      value={websiteUrl}
      onChange={(e) => setWebsiteUrl(e.target.value)}
    />
    <button onClick={uploadWebsite} disabled={uploading}>
      Add Website
    </button>
  </div>
</div>
          <div className="input-box">
            <input
              type="text"
              placeholder="Ask anything about your documents..."
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && sendMessage()}
            />

            <button onClick={sendMessage} disabled={loading}>
              <Send size={19} />
            </button>
          </div>

          <p>RAGAS2 AI Assistant • Powered by Gemini</p>
        </footer>
      </main>
    </div>
  );
}

export default App;