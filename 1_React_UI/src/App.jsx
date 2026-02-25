import { useState, useEffect } from 'react'
import './App.css'

function App() {
  const [url, setUrl] = useState('')
  const [statusMessage, setStatusMessage] = useState('')
  const [isDownloading, setIsDownloading] = useState(false)
  const [queue, setQueue] = useState([])

  // 🔄 THE RADAR: Pings .NET every 0.5 seconds for live updates
  useEffect(() => {
    const fetchQueue = async () => {
      try {
        const response = await fetch('http://localhost:5215/api/download');
        const data = await response.json();
        setQueue(data);
      } catch (error) {
        console.error("Could not reach .NET Vault");
      }
    };

    fetchQueue();
    const interval = setInterval(fetchQueue, 500);
    return () => clearInterval(interval);
  }, []);

  const handleDownload = async () => {
    if (!url) return;
    
    setIsDownloading(true);
    setStatusMessage('Sending link to Python Engine...');

    try {
        const response = await fetch('http://localhost:8001/download', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ url: url })
        });

        const data = await response.json();
        setStatusMessage(data.message);
    } catch (error) {
        setStatusMessage('Error: Could not reach the Python agent. Is port 8001 running?');
    } finally {
        setIsDownloading(false);
        setUrl('');
    }
  }

  // 🧹 THE ERASER: Calls .NET to remove 100% completed tasks
  const handleClearCompleted = async () => {
    try {
        await fetch('http://localhost:5215/api/download/clear', { method: 'DELETE' });
        // The radar will automatically catch the updated queue on its next 0.5s sweep!
    } catch (error) {
        console.error("Failed to clear downloads");
    }
  }

  return (
    <div className="container" style={{ maxWidth: '800px', margin: '0 auto', fontFamily: 'sans-serif' }}>
      <h1 style={{ textAlign: 'center' }}>🚀 TurboStream</h1>
      <p style={{ textAlign: 'center', marginBottom: '30px' }}>Your Personal High-Speed Download Manager</p>

      <div className="download-box" style={{ display: 'flex', justifyContent: 'center', marginBottom: '20px' }}>
        <input 
          type="text" 
          placeholder="Paste your link here..." 
          value={url}
          onChange={(e) => setUrl(e.target.value)}
          disabled={isDownloading}
          style={{ width: '400px', padding: '12px', marginRight: '10px', borderRadius: '5px', border: '1px solid #ccc' }}
        />
        <button 
          onClick={handleDownload} 
          disabled={isDownloading || !url}
          style={{ padding: '12px 24px', cursor: 'pointer', backgroundColor: '#007bff', color: 'white', border: 'none', borderRadius: '5px', fontWeight: 'bold' }}
        >
          {isDownloading ? 'Processing...' : 'Turbo Download'}
        </button>
      </div>

      {statusMessage && (
        <div style={{ padding: '15px', backgroundColor: '#e3f2fd', color: '#0d47a1', borderRadius: '5px', marginBottom: '30px' }}>
          <strong>Status:</strong> {statusMessage}
        </div>
      )}

      {/* 📊 THE LIVE PROGRESS DASHBOARD */}
      <div className="queue-section" style={{ marginTop: '40px', textAlign: 'left' }}>
        
        {/* Header with the new Clear button! */}
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '15px' }}>
            <h2 style={{ margin: 0 }}>📥 Active Downloads</h2>
            <button 
                onClick={handleClearCompleted}
                style={{ padding: '8px 15px', backgroundColor: '#dc3545', color: 'white', border: 'none', borderRadius: '5px', cursor: 'pointer', fontWeight: 'bold' }}
            >
                Clear Completed
            </button>
        </div>
        
        {queue.length === 0 ? (
            <p style={{ color: '#666' }}>No downloads in queue.</p>
        ) : (
            queue.map((item) => (
                <div key={item.id} style={{ 
                    backgroundColor: '#ffffff', 
                    padding: '20px', 
                    borderRadius: '8px', 
                    marginBottom: '15px',
                    boxShadow: '0 4px 6px rgba(0,0,0,0.1)',
                    border: '1px solid #eaeaea',
                    color: '#333'
                }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '10px' }}>
                        <strong style={{ wordBreak: 'break-all', fontSize: '1.1em' }}>
                            {item.originalUrl ? item.originalUrl.split('/').pop() : 'Unknown File'}
                        </strong>
                        <span style={{ 
                            color: item.progress === 100 ? '#28a745' : '#007bff',
                            fontWeight: 'bold'
                        }}>
                            {item.progress}% - {item.status}
                        </span>
                    </div>
                    
                    <div style={{ width: '100%', backgroundColor: '#e9ecef', borderRadius: '5px', height: '15px', overflow: 'hidden' }}>
                        <div style={{ 
                            width: `${item.progress}%`, 
                            backgroundColor: item.progress === 100 ? '#28a745' : '#007bff', 
                            height: '100%',
                            transition: 'width 0.5s ease-in-out'
                        }}></div>
                    </div>
                </div>
            ))
        )}
      </div>
    </div>
  )
}

export default App