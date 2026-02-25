import { useState } from 'react'
import './App.css'

function App() {
  const [url, setUrl] = useState('')
  const [statusMessage, setStatusMessage] = useState('')
  const [isDownloading, setIsDownloading] = useState(false)

  const handleDownload = async () => {
    if (!url) return;
    
    setIsDownloading(true);
    setStatusMessage('Sending link to TurboDetective...');

    try {
        // This sends the link to your Python Agent on port 8001
        const response = await fetch('http://localhost:8001/download', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ url: url })
        });

        const data = await response.json();
        setStatusMessage(data.message); // Displays the success message from Python
    } catch (error) {
        setStatusMessage('Error: Could not reach the Python agent. Is port 8001 running?');
    } finally {
        setIsDownloading(false);
        setUrl(''); // Clear the input bar
    }
  }

  return (
    <div className="container">
      <h1>🚀 TurboStream</h1>
      <p>Your Personal High-Speed Download Manager</p>

      <div className="download-box">
        <input 
          type="text" 
          placeholder="Paste your link here (e.g., https://example.com/file.zip)" 
          value={url}
          onChange={(e) => setUrl(e.target.value)}
          disabled={isDownloading}
          style={{ width: '400px', padding: '10px', marginRight: '10px' }}
        />
        <button 
          onClick={handleDownload} 
          disabled={isDownloading || !url}
          style={{ padding: '10px 20px', cursor: 'pointer' }}
        >
          {isDownloading ? 'Processing...' : 'Turbo Download'}
        </button>
      </div>

      {statusMessage && (
        <div style={{ marginTop: '20px', padding: '15px', backgroundColor: '#2a2a2a', borderRadius: '5px' }}>
          <strong>Status:</strong> {statusMessage}
        </div>
      )}
    </div>
  )
}

export default App