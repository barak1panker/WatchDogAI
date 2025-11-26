import { useEffect, useState } from "react";

function App() {
  const [alerts, setAlerts] = useState([]);
  const [status, setStatus] = useState("disconnected");

  useEffect(() => {
    const ws = new WebSocket("ws://localhost:8000/ws/alerts");

    ws.onopen = () => {
      setStatus("connected");
      // השרת כרגע מצפה ל-receive_text, אז נשלח משהו כל כמה זמן
      // אבל מאחר שאנחנו לא באמת צריכים, אפשר לשלוח heartbeat ריק
      ws.send("client_connected");
    };

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        // מוסיפים את ההתראה הראשונה למעלה
        setAlerts((prev) => [data, ...prev]);
      } catch (err) {
        console.error("Failed to parse message:", err);
      }
    };

    ws.onclose = () => {
      setStatus("disconnected");
    };

    ws.onerror = (err) => {
      console.error("WebSocket error:", err);
      setStatus("error");
    };

    // ניקוי
    return () => {
      ws.close();
    };
  }, []);

  return (
    <div style={{ padding: "16px", fontFamily: "sans-serif" }}>
      <h1>SafeVision – Realtime Violence Alerts</h1>
      <p>WebSocket status: {status}</p>

      <h2>Alerts</h2>
      {alerts.length === 0 && <p>No alerts yet...</p>}

      {alerts.map((alert, idx) => (
        <div
          key={idx}
          style={{
            border: "1px solid #ccc",
            marginBottom: "8px",
            padding: "8px",
            borderRadius: "4px",
          }}
        >
          <div><b>Camera:</b> {alert.camera_id}</div>
          <div><b>Probability:</b> {alert.probability.toFixed(2)}</div>
          <div>
            <b>Time:</b>{" "}
            {new Date(alert.timestamp * 1000).toLocaleTimeString()}
          </div>
          <div><b>Type:</b> {alert.type}</div>
        </div>
      ))}
    </div>
  );
}

export default App;
