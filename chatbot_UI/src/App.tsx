import { useState } from 'react';
import LandingPage from './LandingPage';
import ChatInterface from './chatinterface'; // Create this next

function App() {
  const [showChat, setShowChat] = useState(false);

  // This function sends data to your Python backend (server.py)
  const handleSendMessage = async (message: string) => {
    try {
      const response = await fetch('http://localhost:8000/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          messages: [{ role: 'user', content: message }],
          language: 'en'
        }),
      });
      return await response.json();
    } catch (error) {
      console.error("Backend offline:", error);
    }
  };

  return (
    <div className="app">
      {!showChat ? (
        <LandingPage onStartChat={() => setShowChat(true)} />
      ) : (
        <ChatInterface onSend={handleSendMessage} onBack={() => setShowChat(false)} />
      )}
    </div>
  );
}
export default App;