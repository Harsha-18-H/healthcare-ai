import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';

function Result() {
  const navigate = useNavigate();
  const [result, setResult] = useState(null);

  useEffect(() => {
    const savedResult = localStorage.getItem('prediction_result');
    if (!savedResult) {
      navigate('/predict');
      return;
    }
    setResult(JSON.parse(savedResult));
  }, [navigate]);

  if (!result) return <div style={styles.loading}>Loading...</div>;

  const top1 = result.top3_predictions[0];

  return (
    <div style={styles.container}>
      <div style={styles.card}>

        {/* Header */}
        <h2 style={styles.title}>🏥 AI Diagnosis Result</h2>

        {/* Top Prediction */}
        <div style={styles.mainPrediction}>
          <p style={styles.mainLabel}>Primary Diagnosis</p>
          <h1 style={styles.diseaseName}>
            {top1.disease.toUpperCase()}
          </h1>
          <div style={styles.confidenceBar}>
            <div
              style={{
                ...styles.confidenceFill,
                width: `${top1.confidence}%`
              }}
            />
          </div>
          <p style={styles.confidenceText}>
            Confidence: {top1.confidence}%
          </p>
        </div>

        {/* Top 3 Predictions */}
        <div style={styles.section}>
          <h3 style={styles.sectionTitle}>📊 Top 3 Possible Conditions</h3>
          {result.top3_predictions.map((pred, i) => (
            <div key={i} style={styles.predictionRow}>
              <span style={styles.rank}>#{i + 1}</span>
              <span style={styles.diseasePill}>{pred.disease}</span>
              <span style={styles.confBadge}>{pred.confidence}%</span>
            </div>
          ))}
        </div>

        {/* SHAP Explanation */}
        <div style={styles.section}>
          <h3 style={styles.sectionTitle}>🧠 Why this diagnosis?</h3>
          <p style={styles.shapSubtitle}>
            Top symptoms contributing to this prediction:
          </p>
          {Object.entries(result.shap_explanation).map(([symptom, value], i) => (
            <div key={i} style={styles.shapRow}>
              <span style={styles.shapSymptom}>{symptom}</span>
              <span style={{
                ...styles.shapBadge,
                background: value > 0 ? '#e8f5e9' : '#ffebee',
                color: value > 0 ? '#2e7d32' : '#c62828'
              }}>
                {value > 0 ? '↑ supports' : '↓ against'} ({round(value, 2)})
              </span>
            </div>
          ))}
        </div>

        {/* GenAI Recommendation */}
        <div style={styles.section}>
          <h3 style={styles.sectionTitle}>💊 AI Health Recommendation</h3>
          <div style={styles.recommendation}>
            {result.recommendation}
          </div>
        </div>

        {/* Personalization */}
        {result.personalization && (
          <div style={styles.section}>
            <h3 style={styles.sectionTitle}>👤 Personal Risk Assessment</h3>

            {/* Urgency */}
            <div style={{
              ...styles.urgencyBox,
              background: result.personalization.urgency.includes('🔴')
                ? '#ffebee' : result.personalization.urgency.includes('🟡')
                ? '#fff8e1' : '#e8f5e9'
            }}>
              {result.personalization.urgency}
            </div>

            {/* Risk Factors */}
            <h4 style={styles.subTitle}>Risk Factors:</h4>
            {result.personalization.risk_factors.map((risk, i) => (
              <div key={i} style={styles.riskRow}>{risk}</div>
            ))}

            {/* Personalized Advice */}
            <h4 style={styles.subTitle}>Personalized Advice:</h4>
            {result.personalization.personalized_advice.map((advice, i) => (
              <div key={i} style={styles.adviceRow}>💡 {advice}</div>
            ))}

            {/* Recovery */}
            <div style={styles.recoveryBox}>
              ⏱️ Estimated Recovery: {result.personalization.estimated_recovery}
            </div>
          </div>
        )}

        {/* Disclaimer */}
        <div style={styles.disclaimer}>
          ⚠️ This is AI assistance only — not a substitute for professional
          medical advice. Always consult a qualified doctor.
        </div>

        {/* Action Buttons */}
        <div style={styles.buttons}>
          <button
            style={styles.feedbackBtn}
            onClick={() => navigate('/feedback')}
          >
            📝 Give Feedback
          </button>
          <button
            style={styles.newBtn}
            onClick={() => navigate('/predict')}
          >
            🔄 New Prediction
          </button>
        </div>

      </div>
    </div>
  );
}

// Helper
function round(value, decimals) {
  return Math.round(value * Math.pow(10, decimals)) / Math.pow(10, decimals);
}

const styles = {
  container: {
    minHeight: '100vh',
    background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
    padding: '30px 20px',
    fontFamily: 'Arial, sans-serif'
  },
  card: {
    background: 'white',
    borderRadius: '20px',
    padding: '40px',
    maxWidth: '800px',
    margin: '0 auto',
    boxShadow: '0 20px 60px rgba(0,0,0,0.2)'
  },
  loading: {
    textAlign: 'center',
    padding: '50px',
    fontSize: '1.5rem'
  },
  title: {
    fontSize: '1.8rem',
    color: '#333',
    textAlign: 'center',
    marginBottom: '30px'
  },
  mainPrediction: {
    background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
    borderRadius: '15px',
    padding: '30px',
    textAlign: 'center',
    marginBottom: '30px',
    color: 'white'
  },
  mainLabel: {
    fontSize: '0.9rem',
    opacity: 0.8,
    marginBottom: '10px'
  },
  diseaseName: {
    fontSize: '2rem',
    marginBottom: '15px',
    textTransform: 'capitalize'
  },
  confidenceBar: {
    background: 'rgba(255,255,255,0.3)',
    borderRadius: '10px',
    height: '10px',
    marginBottom: '10px',
    overflow: 'hidden'
  },
  confidenceFill: {
    background: 'white',
    height: '100%',
    borderRadius: '10px',
    transition: 'width 1s ease'
  },
  confidenceText: {
    fontSize: '1rem',
    opacity: 0.9
  },
  section: {
    marginBottom: '25px',
    borderBottom: '1px solid #f0f0f0',
    paddingBottom: '25px'
  },
  sectionTitle: {
    color: '#4a6cf7',
    marginBottom: '15px'
  },
  predictionRow: {
    display: 'flex',
    alignItems: 'center',
    gap: '15px',
    marginBottom: '10px'
  },
  rank: {
    fontWeight: 'bold',
    color: '#999',
    width: '30px'
  },
  diseasePill: {
    flex: 1,
    background: '#f0f4ff',
    padding: '8px 15px',
    borderRadius: '20px',
    color: '#333',
    textTransform: 'capitalize'
  },
  confBadge: {
    background: '#4a6cf7',
    color: 'white',
    padding: '5px 12px',
    borderRadius: '20px',
    fontSize: '0.85rem'
  },
  shapSubtitle: {
    color: '#666',
    marginBottom: '10px',
    fontSize: '0.9rem'
  },
  shapRow: {
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'space-between',
    marginBottom: '8px',
    padding: '8px',
    background: '#fafafa',
    borderRadius: '8px'
  },
  shapSymptom: {
    color: '#333',
    textTransform: 'capitalize'
  },
  shapBadge: {
    padding: '4px 12px',
    borderRadius: '20px',
    fontSize: '0.85rem',
    fontWeight: 'bold'
  },
  recommendation: {
    background: '#f8f9ff',
    padding: '20px',
    borderRadius: '10px',
    color: '#333',
    lineHeight: '1.8',
    fontSize: '0.95rem',
    whiteSpace: 'pre-wrap'
  },
  urgencyBox: {
    padding: '12px 20px',
    borderRadius: '10px',
    fontWeight: 'bold',
    marginBottom: '15px',
    fontSize: '0.95rem'
  },
  subTitle: {
    color: '#555',
    marginBottom: '8px',
    marginTop: '15px'
  },
  riskRow: {
    background: '#fff3e0',
    padding: '8px 15px',
    borderRadius: '8px',
    marginBottom: '6px',
    fontSize: '0.9rem',
    color: '#e65100'
  },
  adviceRow: {
    background: '#f0f4ff',
    padding: '8px 15px',
    borderRadius: '8px',
    marginBottom: '6px',
    fontSize: '0.9rem',
    color: '#333'
  },
  recoveryBox: {
    background: '#e8f5e9',
    padding: '12px 20px',
    borderRadius: '10px',
    color: '#2e7d32',
    fontWeight: 'bold',
    marginTop: '15px'
  },
  disclaimer: {
    background: '#fff3e0',
    padding: '15px',
    borderRadius: '10px',
    color: '#e65100',
    fontSize: '0.85rem',
    textAlign: 'center',
    marginBottom: '25px'
  },
  buttons: {
    display: 'flex',
    gap: '15px'
  },
  feedbackBtn: {
    flex: 1,
    background: 'white',
    color: '#4a6cf7',
    border: '2px solid #4a6cf7',
    padding: '12px',
    borderRadius: '30px',
    fontSize: '1rem',
    cursor: 'pointer',
    fontWeight: 'bold'
  },
  newBtn: {
    flex: 1,
    background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
    color: 'white',
    border: 'none',
    padding: '12px',
    borderRadius: '30px',
    fontSize: '1rem',
    cursor: 'pointer',
    fontWeight: 'bold'
  }
};

export default Result;
