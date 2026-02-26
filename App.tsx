import { Routes, Route, Link, useLocation } from 'react-router-dom';
import Home from './Home';
import Benefits from './Benefits';
import Results from './Results';
import './App.css';

function App() {
  const location = useLocation();

  return (
    <div className="app-container">
      {/* Global Navigation Sidebar */}
      <nav className="global-nav">
        <div className="nav-logo-container">
          <img src="/logo.png" alt="PALMO" className="nav-logo" />
        </div>
        <ul className="nav-links">
          <li>
            <Link to="/" className={`nav-link ${location.pathname === '/' ? 'active' : ''}`}>
              <span className="icon">🛰️</span>
              <span className="text">Scanner</span>
            </Link>
          </li>
          <li>
            <Link to="/results" className={`nav-link ${location.pathname === '/results' ? 'active' : ''}`}>
              <span className="icon">🖼️</span>
              <span className="text">Results</span>
            </Link>
          </li>
          <li>
            <Link to="/benefits" className={`nav-link ${location.pathname === '/benefits' ? 'active' : ''}`}>
              <span className="icon">📖</span>
              <span className="text">Benefits</span>
            </Link>
          </li>
        </ul>
      </nav>

      {/* Main Content Area */}
      <div className="page-wrapper">
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/results" element={<Results />} />
          <Route path="/benefits" element={<Benefits />} />
        </Routes>
      </div>
    </div>
  );
}

export default App;
