import React from "react";
import { Routes, Route } from "react-router-dom";
import ProductList from "./components/ProductList";
import AICodeGenerator from "./components/AICodeGenerator";
import "./App.css";

function App() {
  return (
    <div className="App">
      <header className="App-header">
        <h1>Shopify App Scaffold</h1>
        <nav>
          <a href="/">Products</a> |{" "}
          <a href="/ai-generator">AI Code Generator</a>
        </nav>
      </header>
      <main>
        <Routes>
          <Route path="/" element={<ProductList />} />
          <Route path="/ai-generator" element={<AICodeGenerator />} />
        </Routes>
      </main>
    </div>
  );
}

export default App;
