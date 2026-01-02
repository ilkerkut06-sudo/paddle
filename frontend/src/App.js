import React, { useState, useEffect, useRef } from "react";
import "@/App.css";
import axios from "axios";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Türk plakası komponenti
const TurkishPlate = ({ plateNumber, isAnimating }) => {
  return (
    <div
      data-testid="animated-plate"
      className={`
        fixed top-20 left-1/2 -translate-x-1/2 z-50
        ${isAnimating === 'in' ? 'plate-zoom-in' : ''}
        ${isAnimating === 'out' ? 'plate-zoom-out' : ''}
        ${isAnimating === 'show' ? 'plate-glow' : ''}
      `}
    >
      <div className="relative bg-white rounded-lg p-4 shadow-2xl border-4 border-black">
        {/* Türk bayrağı (sol) */}
        <div className="absolute left-2 top-1/2 -translate-y-1/2 w-8 h-6 bg-red-600 rounded flex items-center justify-center">
          <div className="text-white text-xl">★</div>
        </div>
        
        {/* Plaka numarası */}
        <div className="pl-10 pr-4 font-bold text-3xl tracking-wider text-black font-mono">
          {plateNumber}
        </div>
        
        {/* TR etiketi (sağ) */}
        <div className="absolute right-2 top-1/2 -translate-y-1/2">
          <div className="bg-blue-600 text-white text-xs font-bold px-2 py-1 rounded">
            TR
          </div>
        </div>
      </div>
    </div>
  );
};

// Ana uygulama
function App() {
  const [cameraActive, setCameraActive] = useState(false);
  const [cameraImage, setCameraImage] = useState(null);
  const [detections, setDetections] = useState([]);
  const [plateHistory, setPlateHistory] = useState([]);
  const [currentPlate, setCurrentPlate] = useState(null);
  const [plateAnimation, setPlateAnimation] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  
  const wsRef = useRef(null);
  const plateTimeoutRef = useRef(null);

  // WebSocket bağlantısı
  useEffect(() => {
    if (cameraActive) {
      connectWebSocket();
    } else {
      disconnectWebSocket();
    }

    return () => {
      disconnectWebSocket();
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [cameraActive]);

  // Plaka geçmişini yükle
  useEffect(() => {
    loadPlateHistory();
  }, []);

  const connectWebSocket = () => {
    try {
      const wsUrl = BACKEND_URL.replace('http', 'ws');
      wsRef.current = new WebSocket(`${wsUrl}/api/ws/camera`);

      wsRef.current.onopen = () => {
        console.log('WebSocket bağlantısı kuruldu');
        setError(null);
      };

      wsRef.current.onmessage = (event) => {
        const data = JSON.parse(event.data);

        if (data.type === 'frame') {
          setCameraImage(data.data.image);
          setDetections(data.data.detections || []);

          // Yeni plaka okunduysa animasyon göster
          if (data.data.plates_read && data.data.plates_read.length > 0) {
            const newPlate = data.data.plates_read[0];
            showPlateAnimation(newPlate.plate_number);
            loadPlateHistory(); // Geçmişi güncelle
          }
        } else if (data.type === 'error') {
          setError(data.message);
        }
      };

      wsRef.current.onerror = (error) => {
        console.error('WebSocket hatası:', error);
        setError('Bağlantı hatası oluştu');
      };

      wsRef.current.onclose = () => {
        console.log('WebSocket bağlantısı kapandı');
      };
    } catch (err) {
      console.error('WebSocket bağlantı hatası:', err);
      setError('WebSocket bağlantısı kurulamadı');
    }
  };

  const disconnectWebSocket = () => {
    if (wsRef.current) {
      wsRef.current.close();
      wsRef.current = null;
    }
  };

  const showPlateAnimation = (plateNumber) => {
    // Önceki timeout'u temizle
    if (plateTimeoutRef.current) {
      clearTimeout(plateTimeoutRef.current);
    }

    // Zoom in animasyonu
    setCurrentPlate(plateNumber);
    setPlateAnimation('in');

    // 0.5 saniye sonra glow animasyonuna geç
    setTimeout(() => {
      setPlateAnimation('show');
    }, 500);

    // 3 saniye sonra zoom out animasyonu
    plateTimeoutRef.current = setTimeout(() => {
      setPlateAnimation('out');
      
      // 0.3 saniye sonra plakayı gizle
      setTimeout(() => {
        setCurrentPlate(null);
        setPlateAnimation(null);
      }, 300);
    }, 3000);
  };

  const startCamera = async () => {
    setLoading(true);
    setError(null);

    try {
      const response = await axios.post(`${API}/camera/start`, {
        source: 0 // Webcam
      });

      if (response.data.success) {
        setCameraActive(true);
      } else {
        setError(response.data.message);
      }
    } catch (err) {
      console.error('Kamera başlatma hatası:', err);
      setError(err.response?.data?.message || 'Kamera başlatılamadı');
    } finally {
      setLoading(false);
    }
  };

  const stopCamera = async () => {
    setLoading(true);

    try {
      await axios.post(`${API}/camera/stop`);
      setCameraActive(false);
      setCameraImage(null);
      setDetections([]);
    } catch (err) {
      console.error('Kamera durdurma hatası:', err);
    } finally {
      setLoading(false);
    }
  };

  const loadPlateHistory = async () => {
    try {
      const response = await axios.get(`${API}/plates?limit=20`);
      setPlateHistory(response.data);
    } catch (err) {
      console.error('Plaka geçmişi yükleme hatası:', err);
    }
  };

  const deletePlate = async (plateId) => {
    try {
      await axios.delete(`${API}/plates/${plateId}`);
      loadPlateHistory();
    } catch (err) {
      console.error('Plaka silme hatası:', err);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-blue-900 to-slate-900 text-white">
      {/* Plaka animasyonu */}
      {currentPlate && (
        <TurkishPlate plateNumber={currentPlate} isAnimating={plateAnimation} />
      )}

      {/* Header */}
      <header className="border-b border-white/10 backdrop-blur-sm bg-white/5">
        <div className="container mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 bg-blue-500 rounded-lg flex items-center justify-center">
                <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 10l4.553-2.276A1 1 0 0121 8.618v6.764a1 1 0 01-1.447.894L15 14M5 18h8a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v8a2 2 0 002 2z" />
                </svg>
              </div>
              <div>
                <h1 className="text-2xl font-bold">Plaka Tanıma Sistemi</h1>
                <p className="text-sm text-blue-300">YOLOv10 + PaddleOCR</p>
              </div>
            </div>
            
            <div className="flex items-center gap-4">
              <div className={`px-3 py-1 rounded-full text-sm font-medium ${
                cameraActive 
                  ? 'bg-green-500/20 text-green-300 border border-green-500/30' 
                  : 'bg-gray-500/20 text-gray-300 border border-gray-500/30'
              }`}>
                {cameraActive ? '● Aktif' : '○ Pasif'}
              </div>
            </div>
          </div>
        </div>
      </header>

      <div className="container mx-auto px-6 py-8">
        <div className="grid lg:grid-cols-3 gap-6">
          {/* Sol Panel - Kamera Görüntüsü */}
          <div className="lg:col-span-2">
            <div className="bg-white/5 backdrop-blur-sm border border-white/10 rounded-2xl p-6 shadow-2xl">
              <div className="flex items-center justify-between mb-4">
                <h2 className="text-xl font-semibold">Canlı Kamera</h2>
                <div className="flex gap-2">
                  {!cameraActive ? (
                    <button
                      data-testid="start-camera-btn"
                      onClick={startCamera}
                      disabled={loading}
                      className="px-6 py-2 bg-blue-500 hover:bg-blue-600 disabled:bg-gray-600 disabled:cursor-not-allowed rounded-lg font-medium transition-colors"
                    >
                      {loading ? 'Başlatılıyor...' : 'Kamerayı Başlat'}
                    </button>
                  ) : (
                    <button
                      data-testid="stop-camera-btn"
                      onClick={stopCamera}
                      disabled={loading}
                      className="px-6 py-2 bg-red-500 hover:bg-red-600 disabled:bg-gray-600 disabled:cursor-not-allowed rounded-lg font-medium transition-colors"
                    >
                      {loading ? 'Durduruluyor...' : 'Durdur'}
                    </button>
                  )}
                </div>
              </div>

              {error && (
                <div data-testid="error-message" className="mb-4 p-4 bg-red-500/20 border border-red-500/30 rounded-lg text-red-300">
                  {error}
                </div>
              )}

              <div className="relative aspect-video bg-black/50 rounded-lg overflow-hidden">
                {cameraImage ? (
                  <img
                    data-testid="camera-feed"
                    src={cameraImage}
                    alt="Kamera görüntüsü"
                    className="w-full h-full object-contain"
                  />
                ) : (
                  <div className="absolute inset-0 flex flex-col items-center justify-center text-gray-400">
                    <svg className="w-16 h-16 mb-4 animate-pulse-slow" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M15 10l4.553-2.276A1 1 0 0121 8.618v6.764a1 1 0 01-1.447.894L15 14M5 18h8a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v8a2 2 0 002 2z" />
                    </svg>
                    <p className="text-lg">Kamera bekleniyor...</p>
                    <p className="text-sm mt-2">YOLOv10 modelini 'modeller/best.pt' klasörüne ekleyin</p>
                  </div>
                )}
              </div>

              {detections.length > 0 && (
                <div data-testid="detections-info" className="mt-4 p-4 bg-blue-500/10 border border-blue-500/20 rounded-lg">
                  <p className="text-sm text-blue-300">
                    <span className="font-semibold">{detections.length}</span> plaka tespit edildi
                  </p>
                </div>
              )}
            </div>
          </div>

          {/* Sağ Panel - Plaka Geçmişi */}
          <div className="lg:col-span-1">
            <div className="bg-white/5 backdrop-blur-sm border border-white/10 rounded-2xl p-6 shadow-2xl">
              <div className="flex items-center justify-between mb-4">
                <h2 className="text-xl font-semibold">Plaka Geçmişi</h2>
                <button
                  data-testid="refresh-history-btn"
                  onClick={loadPlateHistory}
                  className="p-2 hover:bg-white/10 rounded-lg transition-colors"
                  title="Yenile"
                >
                  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
                  </svg>
                </button>
              </div>

              <div className="space-y-3 max-h-[600px] overflow-y-auto pr-2">
                {plateHistory.length === 0 ? (
                  <div className="text-center py-8 text-gray-400">
                    <p>Henüz kayıt yok</p>
                    <p className="text-sm mt-2">Plaka tespit edildiğinde burada görünecek</p>
                  </div>
                ) : (
                  plateHistory.map((plate) => (
                    <div
                      key={plate.id}
                      data-testid={`plate-record-${plate.id}`}
                      className="bg-white/5 border border-white/10 rounded-lg p-4 hover:bg-white/10 transition-colors"
                    >
                      <div className="flex items-start justify-between">
                        <div className="flex-1">
                          <div className="text-lg font-bold font-mono text-blue-300">
                            {plate.plate_number}
                          </div>
                          <div className="text-sm text-gray-400 mt-1">
                            {new Date(plate.timestamp).toLocaleString('tr-TR')}
                          </div>
                          <div className="text-xs text-gray-500 mt-1">
                            Güven: %{(plate.confidence * 100).toFixed(0)}
                          </div>
                        </div>
                        <button
                          data-testid={`delete-plate-${plate.id}`}
                          onClick={() => deletePlate(plate.id)}
                          className="p-2 hover:bg-red-500/20 rounded-lg transition-colors text-red-400"
                          title="Sil"
                        >
                          <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                          </svg>
                        </button>
                      </div>
                    </div>
                  ))
                )}
              </div>
            </div>
          </div>
        </div>

        {/* Alt Bilgi */}
        <div className="mt-8 text-center text-sm text-gray-400">
          <p>Modüler plaka tanıma sistemi - Python 3.11 | YOLOv10 | PaddleOCR</p>
        </div>
      </div>
    </div>
  );
}

export default App;
