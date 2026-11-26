import React, { useEffect, useState } from "react";
import api from "./Services/api.js";

const App = () => {
  const [status, setStatus] = useState("Connecting...");

  useEffect(() => {
    const checkBackend = async () => {
      try {
        const response = await api.get("/health");
        setStatus(response.data.status);
      } catch (error) {
        console.error(error);
        setStatus("Backend connection failed");
      }
    };
    checkBackend();
  }, []);

  return (
    <div>
      <h1>React + Fastapi</h1>
      <h2>{status}</h2>
    </div>
  );
};

export default App;
