import React, { useState } from "react";

interface CodeSnippet {
  backend_model: string;
  backend_api: string;
  frontend_component: string;
  frontend_hook: string;
}

const AICodeGenerator: React.FC = () => {
  const [entity, setEntity] = useState("");
  const [fields, setFields] = useState("");
  const [operations, setOperations] = useState("");
  const [generatedCode, setGeneratedCode] = useState<CodeSnippet | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleGenerate = async () => {
    if (!entity || !fields || !operations) {
      setError("Please fill in all fields");
      return;
    }

    setLoading(true);
    setError("");

    try {
      const response = await fetch("/api/ai/generate-crud", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          entity,
          fields: fields.split(",").map((f) => f.trim()),
          operations: operations.split(",").map((o) => o.trim()),
        }),
      });

      if (!response.ok) {
        throw new Error("Failed to generate code");
      }

      const code = await response.json();
      setGeneratedCode(code);
    } catch (err) {
      setError(err instanceof Error ? err.message : "An error occurred");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <h2>AI Code Generator</h2>
      <p>Generate CRUD code snippets using Claude AI</p>

      <div>
        <label>
          Entity Name:
          <input
            type="text"
            value={entity}
            onChange={(e) => setEntity(e.target.value)}
            placeholder="e.g., Product, User, Order"
          />
        </label>
      </div>

      <div>
        <label>
          Fields (comma-separated):
          <input
            type="text"
            value={fields}
            onChange={(e) => setFields(e.target.value)}
            placeholder="e.g., name, price, description"
          />
        </label>
      </div>

      <div>
        <label>
          Operations (comma-separated):
          <input
            type="text"
            value={operations}
            onChange={(e) => setOperations(e.target.value)}
            placeholder="e.g., create, read, update, delete"
          />
        </label>
      </div>

      <button onClick={handleGenerate} disabled={loading}>
        {loading ? "Generating..." : "Generate Code"}
      </button>

      {error && <div style={{ color: "red" }}>{error}</div>}

      {generatedCode && (
        <div>
          <h3>Generated Code</h3>

          <div>
            <h4>Backend Model</h4>
            <pre>
              <code>{generatedCode.backend_model}</code>
            </pre>
          </div>

          <div>
            <h4>Backend API</h4>
            <pre>
              <code>{generatedCode.backend_api}</code>
            </pre>
          </div>

          <div>
            <h4>Frontend Component</h4>
            <pre>
              <code>{generatedCode.frontend_component}</code>
            </pre>
          </div>

          <div>
            <h4>Frontend Hook</h4>
            <pre>
              <code>{generatedCode.frontend_hook}</code>
            </pre>
          </div>
        </div>
      )}
    </div>
  );
};

export default AICodeGenerator;
