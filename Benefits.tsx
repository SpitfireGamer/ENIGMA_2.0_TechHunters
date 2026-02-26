import './App.css';

function Benefits() {
    return (
        <div className="dashboard page-benefits">
            <header>
                <div className="header-titles">
                    <h1>THE VALUE OF PI-AI MAPPING</h1>
                    <span className="subtitle">Why Lunar Boulder & Crater Detection Saves Missions</span>
                </div>
            </header>

            <div className="main-content benefits-layout">

                <div className="article-container">
                    <div className="article-header">
                        <h2>The Chandrayaan-2 Incident</h2>
                        <p className="article-meta">A lesson in autonomous hazard avoidance</p>
                    </div>

                    <img
                        src="/lander.png"
                        alt="Autonomous Lunar Lander Over Crater Field"
                        className="article-image"
                    />

                    <div className="article-text">
                        <p>
                            In September 2019, the Indian Space Research Organisation (ISRO) attempted to soft-land the <strong>Vikram Lander</strong> of the Chandrayaan-2 mission on the lunar south pole.
                            While the mission was largely successful, the lander unfortunately experienced a hard landing during its final descent phase.
                        </p>
                        <p>
                            Autonomous landing systems on lunar modules map the surface in real-time during descent to find a safe, flat zone. If the descent trajectory brings the lander over unexpectedly dense crater fields or massive boulders that were not identified beforehand, the autonomous system can struggle to recalculate a safe divert maneuver in time.
                        </p>

                        <div className="highlight-quote">
                            "High-resolution orbital mapping identifying boulders and craters is not just for science; it is the fundamental roadmap required to keep multi-million dollar landers from colliding with surface hazards during autonomous touchdown."
                        </div>

                        <p>
                            By using our <strong>Physics-Informed AI (PI-AI)</strong> on orbital imagery (like ISRO's OHRC camera, which has the highest resolution currently orbiting the moon), we can pre-map these exact hazards down to half a meter in size. This creates explicit 'No-Go' zones for future autonomous landing software, like the one successfully used in Chandrayaan-3.
                        </p>

                        <h3>Key Benefits of Our Pipeline:</h3>
                        <ul className="benefits-list">
                            <li><strong>Landing Site Selection:</strong> Automatically filters out areas with boulder density exceeding landing gear tolerances.</li>
                            <li><strong>Rover Navigation:</strong> Provides pathfinding insights by classifying terrain roughness and crater depth.</li>
                            <li><strong>Landslide Prediction:</strong> By measuring mass wasting (boulders at the bottom of craters), we can predict unstable surface slopes.</li>
                        </ul>
                    </div>
                </div>

                <aside className="sidebar right-sidebar">
                    <h2>Mission Stats</h2>

                    <div className="info-card">
                        <h3>Chandrayaan-2</h3>
                        <p>Type: Orbiter, Lander, Rover</p>
                        <p>Target: Lunar South Pole</p>
                        <p>Status: Orbiter active, Lander lost due to braking anomaly and unexpected terrain variations.</p>
                    </div>

                    <div className="info-card mt-4">
                        <h3>OHRC Camera</h3>
                        <p>Source: Chandrayaan-2 Orbiter</p>
                        <p>Resolution: 0.16 to 0.32 meters per pixel.</p>
                        <p>Usage: Unprecedented ability to spot boulders previously invisible to older orbiters.</p>
                    </div>
                </aside>

            </div>
        </div>
    );
}

export default Benefits;
