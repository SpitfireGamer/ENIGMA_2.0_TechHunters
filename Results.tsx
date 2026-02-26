import './App.css';

function Results() {
    const resultData = [
        {
            id: 1,
            image: '/results/1.png',
            boundaries: 'Boulders: 14, Craters: 3',
            terrain: 'High-Hazard / Rocky',
            probability: '82%',
            danger: true
        },
        {
            id: 2,
            image: '/results/2.png',
            boundaries: 'Boulders: 42, Craters: 8',
            terrain: 'Severe Hazard Area',
            probability: '95%',
            danger: true
        },
        {
            id: 3,
            image: '/results/3.png',
            boundaries: 'Boulders: 3, Craters: 1',
            terrain: 'Smooth / Mare Planitia',
            probability: '15%',
            danger: false
        },
        {
            id: 4,
            image: '/results/4.png',
            boundaries: 'Boulders: 12, Craters: 5',
            terrain: 'Moderate Hazard',
            probability: '45%',
            danger: false
        },
        {
            id: 5,
            image: '/results/5.png',
            boundaries: 'Boulders: 8, Craters: 2',
            terrain: 'Moderate Hazard',
            probability: '35%',
            danger: false
        }
    ];

    return (
        <div className="dashboard page-results">
            <header>
                <div className="header-titles">
                    <h1>MODEL INFERENCE RESULTS</h1>
                    <span className="subtitle">Batch Segmentation Outputs & Hazard Analysis</span>
                </div>
            </header>

            <div className="main-content">
                <div className="results-gallery">
                    {resultData.map((res) => (
                        <div key={res.id} className="result-card">
                            <div className="result-image-wrapper">
                                {/* We use a placeholder div that will show an alt text if the image is missing, 
                    but you should drop the 5 images into public/results/1.png etc */}
                                <div className="img-placeholder">
                                    <span className="placeholder-text">Drop image {res.id}.png in public/results/</span>
                                </div>
                                <img
                                    src={res.image}
                                    alt={`Segmentation ${res.id}`}
                                    className="inferred-image"
                                    onError={(e) => {
                                        const target = e.target as HTMLImageElement;
                                        target.style.display = 'none'; // Hide broken image so placeholder below shows
                                    }}
                                />
                            </div>
                            <div className="result-data">
                                <div className="data-row">
                                    <span className="data-label">Detected Boundaries</span>
                                    <span className="data-value">{res.boundaries}</span>
                                </div>
                                <div className="data-row">
                                    <span className="data-label">Terrain Type</span>
                                    <span className="data-value">{res.terrain}</span>
                                </div>
                                <div className="data-row">
                                    <span className="data-label">Landslide Probability</span>
                                    <span className={`data-value ${res.danger ? 'text-danger' : 'text-safe'}`}>
                                        {res.probability}
                                    </span>
                                </div>
                            </div>
                        </div>
                    ))}
                </div>
            </div>
        </div>
    );
}

export default Results;
