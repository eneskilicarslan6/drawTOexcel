import { useState, useEffect } from 'react'
import './App.css'
import { RiDiceLine, RiFileExcel2Fill } from 'react-icons/ri'
import { FaDownload, FaMedal, FaTrash } from 'react-icons/fa'

const API_URL = 'http://localhost:5000/api'

function App() {
  const [file, setFile] = useState(null)
  const [totalNames, setTotalNames] = useState(0)
  const [remaining, setRemaining] = useState(0)
  const [winners, setWinners] = useState([])
  const [newWinners, setNewWinners] = useState([])
  const [drawCount, setDrawCount] = useState(1)
  const [loading, setLoading] = useState(false)
  const [message, setMessage] = useState('')
  const [isUploaded, setIsUploaded] = useState(false)

  useEffect(() => {
    fetchStatus()
  }, [])

  const fetchStatus = async () => {
    try {
      const res = await fetch(`${API_URL}/status`)
      const data = await res.json()
      if (data.success) {
        setTotalNames(data.totalLoaded)
        setRemaining(data.remaining)
        setIsUploaded(data.totalLoaded > 0)
        if (data.totalLoaded > 0) {
          fetchWinners()
        }
      }
    } catch (err) {
      console.error('Status fetch error:', err)
    }
  }

  const fetchWinners = async () => {
    try {
      const res = await fetch(`${API_URL}/winners`)
      const data = await res.json()
      if (data.success) {
        setWinners(data.winners)
        setRemaining(data.remaining)
      }
    } catch (err) {
      console.error('Winners fetch error:', err)
    }
  }

  const handleFileChange = (e) => {
    setFile(e.target.files[0])
  }

  const handleUpload = async () => {
    if (!file) {
      setMessage('Lütfen bir dosya seçin')
      return
    }

    setLoading(true)
    const formData = new FormData()
    formData.append('file', file)

    try {
      const res = await fetch(`${API_URL}/upload`, {
        method: 'POST',
        body: formData
      })
      const data = await res.json()
      
      if (data.success) {
        setMessage(data.message)
        setTotalNames(data.totalNames)
        setRemaining(data.totalNames)
        setIsUploaded(true)
        setWinners([])
        setNewWinners([])
      } else {
        setMessage(data.error)
      }
    } catch (err) {
      setMessage('Yükleme hatası: ' + err.message)
    }
    setLoading(false)
  }

  const handleDraw = async () => {
    if (drawCount <= 0) {
      setMessage('Geçerli bir sayı girin')
      return
    }

    setLoading(true)
    setNewWinners([])

    try {
      const res = await fetch(`${API_URL}/draw`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ count: parseInt(drawCount) })
      })
      const data = await res.json()

      if (data.success) {
        setNewWinners(data.winners)
        setWinners(prev => [...prev, ...data.winners])
        setRemaining(data.remaining)
        setMessage(`${data.winners.length} kişi seçildi!`)
      } else {
        setMessage(data.error)
      }
    } catch (err) {
      setMessage('Çekiliş hatası: ' + err.message)
    }
    setLoading(false)
  }

  const handleClear = async () => {
    if (!window.confirm('Tüm kazananları silmek istediğinize emin misiniz?')) return

    try {
      const res = await fetch(`${API_URL}/clear`, { method: 'POST' })
      const data = await res.json()

      if (data.success) {
        setWinners([])
        setNewWinners([])
        setRemaining(data.remaining)
        setMessage(data.message)
      }
    } catch (err) {
      setMessage('Temizleme hatası: ' + err.message)
    }
  }

  const handleExport = () => {
    window.open(`${API_URL}/export`, '_blank')
  }

  return (
    <div className="app">

      <main className="main">
        <section className="control-panel">
          <div className="upload-section">
            <h2><RiFileExcel2Fill /> Excel Yükle</h2>
            <input
              type="file"
              accept=".xlsx,.xls"
              onChange={handleFileChange}
              className="file-input"
              id="file-upload"
            />
            <label htmlFor="file-upload" className="file-label">
              {file ? file.name : 'Dosya Seç'}
            </label>
            <button onClick={handleUpload} disabled={loading} className="btn btn-upload">
              {loading ? 'Yükleniyor...' : 'Yükle'}
            </button>
          </div>

          {isUploaded && (
            <div className="draw-section">
              <h2><RiDiceLine /> Çekiliş Yap</h2>
              <div className="stats">
                <div className="stat">
                  <span className="stat-number">{totalNames}</span>
                  <span className="stat-label">Toplam</span>
                </div>
                <div className="stat">
                  <span className="stat-number">{remaining}</span>
                  <span className="stat-label">Kalan</span>
                </div>
                <div className="stat">
                  <span className="stat-number">{winners.length}</span>
                  <span className="stat-label">Kazanan</span>
                </div>
              </div>

              <div className="draw-controls">
                <input
                  type="number"
                  min="1"
                  value={drawCount}
                  onChange={(e) => setDrawCount(e.target.value)}
                  className="number-input"
                  placeholder="Kaç kişi?"
                />
                <button onClick={handleDraw} disabled={loading || remaining === 0} className="btn btn-draw">
                  {loading ? '...' : 'ÇEK!'}
                </button>
              </div>

              <div className="action-buttons">
                <button onClick={handleClear} className="btn btn-clear" disabled={winners.length === 0}>
                  <FaTrash /> 
                </button>
                <button onClick={handleExport} className="btn btn-export" disabled={winners.length === 0}>
                  <FaDownload /> 
                </button>
              </div>
            </div>
          )}

          {message && <div className="message">{message}</div>}
        </section>

        <section className="winners-panel">
          <h2><FaMedal /> Kazananlar</h2>
          
          {newWinners.length > 0 && (
            <div className="new-winners">
              {newWinners.map((winner, idx) => (
                <div key={`new-${idx}`} className="winner-card new">
                  {winner}
                </div>
              ))}
            </div>
          )}

          <div className="winners-list">
            {winners.filter(w => !newWinners.includes(w)).map((winner, idx) => (
              <div key={idx} className="winner-card">
                {winner}
              </div>
            ))}
          </div>

          {winners.length === 0 && (
            <div className="empty-state">
              Henüz kazanan yok.<br />
              Çekiliş yaparak başlayın!
            </div>
          )}
        </section>
      </main>
    </div>
  )
}

export default App