import React, { useState } from "react";
import "./App.css";

function App() {
  const [darkMode, setDarkMode] = useState(false);
  const [file, setFile] = useState(null);
  const [dragActive, setDragActive] = useState(false);
  const [loading, setLoading] = useState(false);

  const [result, setResult] = useState(null);

  const handleFileChange = (e) => setFile(e.target.files[0]);

  const handleDragOver = (e) => {
    e.preventDefault();
    setDragActive(true);
  };

  const handleDragLeave = () => setDragActive(false);

  const handleDrop = (e) => {
    e.preventDefault();
    setDragActive(false);
    if (e.dataTransfer.files.length > 0) setFile(e.dataTransfer.files[0]);
  };

  const downloadText = () => {
    const blob = new Blob([result.extracted_text], { type: "text/plain" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "extracted_text.txt";
    a.click();
  };

  const downloadSuggestions = () => {
    const blob = new Blob([result.suggestions], { type: "text/plain" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "suggestions.txt";
    a.click();
  };

  const generateHashtags = (keywords) => {
    return keywords.map((k) => "#" + k.replace(/\s+/g, "")).slice(0, 10);
  };

  const highlightKeywords = (text, keywords) => {
    let highlighted = text;
    keywords.forEach((word) => {
      const regex = new RegExp(`\\b${word}\\b`, "gi");
      highlighted = highlighted.replace(
        regex,
        `<mark class="highlight">${word}</mark>`
      );
    });
    return highlighted;
  };

  const handleAnalyze = async () => {
    if (!file) return alert("Please upload a file first.");

    const formData = new FormData();
    formData.append("file", file);

    setLoading(true);
    setResult(null); // Hide previous results

    try {
      const response = await fetch("http://localhost:8000/api/analyze", {
        method: "POST",
        body: formData,
      });

      const data = await response.json();
      setLoading(false);

      if (!response.ok) {
        alert(data.detail || "Error analyzing file");
        return;
      }

      setResult(data);
    } catch (error) {
      setLoading(false);
      alert("Server error");
    }
  };

  return (
    <div className={darkMode ? "dark" : ""}>
      {/* DARK MODE BUTTON */}
      <button className="theme-toggle" onClick={() => setDarkMode(!darkMode)}>
        {darkMode ? "☀ Light" : "🌙 Dark"}
      </button>

      {/* HEADER */}
      <h1 className="title">Social Media Analyzer</h1>

      <p className="subtitle">
        Analyze PDF/Text content and get engagement suggestions.
      </p>

      <p className="powered">
        <b>Powered by</b> BIDISHA BISWAS
      </p>

      {/* UPLOAD BOX */}
      <label
        className={`upload-box ${dragActive ? "drag-active" : ""}`}
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
      >
        <div className="upload-content">
          <img src="https://img.icons8.com/ios-filled/100/ffffff/pdf.png" alt="pdf" />
          <p>{file ? file.name : "CHOOSE FILE"}<br /><small>or drop file here</small></p>
        </div>
        <input type="file" onChange={handleFileChange} />
      </label>

      {/* ANALYZE BUTTON */}
      <button className="analyze-btn" onClick={handleAnalyze} disabled={loading}>
        {loading ? "⏳ Analyzing..." : "🚀 Analyze File"}
      </button>

      {/* ONLY SHOW AFTER ANALYSIS */}
      {result && (
        <div className="results-container">

          {/* EXTRACTED TEXT */}
          <div className="result-box">
            <h2>📄 Extracted Text</h2>
            <button className="download-btn" onClick={downloadText}>⬇ Download Text</button>

            <div
              className="text-box"
              dangerouslySetInnerHTML={{
                __html: highlightKeywords(
                  result.extracted_text,
                  result.meta.keywords || []
                ),
              }}
            />
          </div>

          {/* KEYWORDS + HASHTAGS */}
          <div className="result-box">
            <h2>🔑 Keywords & Hashtags</h2>

            <div className="keywords">
              {result.meta.keywords?.map((k, i) => (
                <span key={i} className="keyword-tag">{k}</span>
              ))}
            </div>

            <h3>Suggested Hashtags:</h3>
            <div className="hashtags">
              {generateHashtags(result.meta.keywords || []).map((h, i) => (
                <span key={i} className="hashtag">{h}</span>
              ))}
            </div>
          </div>

          {/* SUGGESTIONS */}
          <div className="result-box">
            <h2>💡 Suggestions</h2>
            <button className="download-btn" onClick={downloadSuggestions}>
              ⬇ Download Suggestions
            </button>
            <p className="suggestion-text">{result.suggestions}</p>
          </div>

          {/* METADATA */}
          <div className="result-box">
            <h2>📌 Metadata</h2>
            <p><b>Filename:</b> {result.filename}</p>
            <p><b>Word Count:</b> {result.meta.word_count}</p>
            <p><b>Characters:</b> {result.meta.char_count}</p>
            <p><b>Reading Time:</b> {result.meta.reading_time} min</p>
          </div>

        </div>
      )}
    </div>
  );
}

export default App;
