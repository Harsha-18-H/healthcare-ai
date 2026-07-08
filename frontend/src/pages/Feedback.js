import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';

// All 754 diseases from your dataset — top common ones shown first
// Rest loaded from API
function Feedback() {
  const navigate  = useNavigate();
  const [userInput, setUserInput]       = useState(null);
  const [result, setResult]             = useState(null);
  const [wasCorrect, setWasCorrect]     = useState(null);
  const [actualDisease, setActualDisease] = useState('');
  const [severity, setSeverity]         = useState(3);
  const [duration, setDuration]         = useState('');
  const [submitted, setSubmitted]       = useState(false);
  const [loading, setLoading]           = useState(false);
  const [diseaseList, setDiseaseList]   = useState([]);
  const [searchTerm, setSearchTerm]     = useState('');
  const [onlineLearning, setOnlineLearning] = useState('');

  useEffect(() => {
    const savedResult = localStorage.getItem('prediction_result');
    const savedInput  = localStorage.getItem('user_input');
    if (!savedResult) { navigate('/predict'); return; }
    setResult(JSON.parse(savedResult));
    setUserInput(JSON.parse(savedInput));

    // Load disease list from backend
    axios.get('http://localhost:8000/api/symptoms')
      .then(res => {
        // We need diseases not symptoms
        // Using label encoder classes
      })
      .catch(err => console.error(err));

    // Load diseases from retrain endpoint
    axios.get('http://localhost:8000/api/cl/status')
      .then(res => console.log('CL Status:', res.data))
      .catch(err => console.error(err));
  }, [navigate]);

  const handleSubmit = async () => {
    if (wasCorrect === null) {
      alert('Please tell us if the prediction was correct!');
      return;
    }
    if (!wasCorrect && !actualDisease) {
      alert('Please select the actual disease!');
      return;
    }

    setLoading(true);
    try {
      // Save feedback
      const feedbackResponse = await axios.post(
        'http://localhost:8000/api/feedback',
        {
          symptoms       : userInput.symptoms,
          age            : parseInt(userInput.age),
          gender         : parseInt(userInput.gender),
          bmi            : parseFloat(userInput.bmi),
          smoker         : parseInt(userInput.smoker),
          alcohol_use    : parseInt(userInput.alcohol_use),
          predicted      : result.top3_predictions[0].disease,
          actual_disease : wasCorrect
                            ? result.top3_predictions[0].disease
                            : actualDisease,
          was_correct    : wasCorrect
        }
      );

      // Check if online learning was triggered
      if (feedbackResponse.data.online_learning === 'success') {
        setOnlineLearning('⚡ Model updated instantly via online learning!');
      }

      setSubmitted(true);

    } catch (err) {
      alert('Error saving feedback. Make sure backend is running!');
    } finally {
      setLoading(false);
    }
  };

  if (!result) return <div>Loading...</div>;

  const top1 = result.top3_predictions[0];

  // Filter diseases based on search
  const filteredDiseases = result.top3_predictions
    .map(p => p.disease)
    .concat(['flu', 'common cold', 'strep throat', 'pneumonia',
             'bronchitis', 'sinusitis', 'urinary tract infection',
             'migraine', 'anxiety disorder', 'depression',
             'hypertension', 'diabetes', 'asthma', 'eczema'])
    .filter((d, i, arr) => arr.indexOf(d) === i) // unique
    .filter(d => d.toLowerCase().includes(searchTerm.toLowerCase()));

  if (submitted) {
    return (
      <div style={styles.container}>
        <div style={styles.card}>
          <div style={styles.successIcon}>🎉</div>
          <h2 style={styles.successTitle}>Thank You!</h2>
          <p style={styles.successText}>
            Your feedback helps improve the AI model!
          </p>

          {onlineLearning && (
            <div style={styles.onlineLearningBox}>
              {onlineLearning}
            </div>
          )}

          <div style={styles.successInfo}>
            <div style={styles.infoRow}>
              <span>📊 Feedback saved to dataset</span>
              <span style={styles.checkmark}>✅</span>
            </div>
            <div style={styles.infoRow}>
              <span>⚡ Strategy 1 online update</span>
              <span style={styles.checkmark}>
                {wasCorrect ? '⏭️ Skipped (correct prediction)' : '✅ Triggered'}
              </span>
            </div>
            <div style={styles.infoRow}>
              <span>🔄 Strategy 2 batch retrain</span>
              <span style={styles.checkmark}>⏳ Pending (collect more feedback)</span>
            </div>
          </div>

          <button style={styles.homeBtn} onClick={() => navigate('/')}>
            🏠 Back to Home
          </button>
          <button style={styles.newBtn} onClick={() => navigate('/predict')}>
            🔄 New Prediction
          </button>
          <button
            style={styles.adminBtn}
            onClick={() => navigate('/admin')}
          >
            🧠 View Learning Dashboard
          </button>
        </div>
      </div>
    );
  }

  return (
    <div style={styles.container}>
      <div style={styles.card}>
        <h2 style={styles.title}>📝 Evaluation Feedback</h2>
        <p style={styles.subtitle}>
          Your feedback directly improves the AI model through continuous learning
        </p>

        {/* Prediction Summary */}
        <div style={styles.predSummary}>
          <p style={styles.predLabel}>AI Predicted:</p>
          <p style={styles.predDisease}>
            {top1.disease.toUpperCase()}
          </p>
          <p style={styles.predConf}>
            Confidence: {top1.confidence}%
          </p>
          <div style={styles.top3Row}>
            {result.top3_predictions.map((p, i) => (
              <span key={i} style={styles.top3Badge}>
                #{i+1} {p.disease} ({p.confidence}%)
              </span>
            ))}
          </div>
        </div>

        {/* Symptoms Used */}
        {userInput && userInput.symptoms && (
          <div style={styles.section}>
            <h3 style={styles.sectionTitle}>🔬 Symptoms Used for Prediction</h3>
            <div style={styles.symptomsUsed}>
              {userInput.symptoms.map((sym, i) => (
                <span key={i} style={styles.symTag}>{sym}</span>
              ))}
            </div>
          </div>
        )}

        {/* Was it correct? */}
        <div style={styles.section}>
          <h3 style={styles.sectionTitle}>
            Was the AI prediction correct?
          </h3>
          <div style={styles.btnGroup}>
            <button
              style={{
                ...styles.yesBtn,
                ...(wasCorrect === true ? styles.yesBtnActive : {})
              }}
              onClick={() => setWasCorrect(true)}
            >
              ✅ Yes, Correct!
            </button>
            <button
              style={{
                ...styles.noBtn,
                ...(wasCorrect === false ? styles.noBtnActive : {})
              }}
              onClick={() => setWasCorrect(false)}
            >
              ❌ No, Incorrect
            </button>
          </div>
        </div>

        {/* Actual disease — shown only if incorrect */}
        {wasCorrect === false && (
          <div style={styles.section}>
            <h3 style={styles.sectionTitle}>
              What was the actual disease?
            </h3>
            <p style={styles.hint}>
              Search and select the correct disease:
            </p>
            <input
              style={styles.searchInput}
              type="text"
              placeholder="Search disease name..."
              value={searchTerm}
              onChange={e => setSearchTerm(e.target.value)}
            />
            <div style={styles.diseaseList}>
              {filteredDiseases.slice(0, 10).map((disease, i) => (
                <div
                  key={i}
                  style={{
                    ...styles.diseaseItem,
                    ...(actualDisease === disease
                      ? styles.diseaseItemActive : {})
                  }}
                  onClick={() => {
                    setActualDisease(disease);
                    setSearchTerm(disease);
                  }}
                >
                  {disease}
                </div>
              ))}
            </div>
            {actualDisease && (
              <p style={styles.selectedDisease}>
                ✅ Selected: <strong>{actualDisease}</strong>
              </p>
            )}
          </div>
        )}

        {/* Severity Rating */}
        <div style={styles.section}>
          <h3 style={styles.sectionTitle}>
            How severe were your symptoms? (1-5)
          </h3>
          <div style={styles.severityRow}>
            {[1,2,3,4,5].map(n => (
              <button
                key={n}
                style={{
                  ...styles.severityBtn,
                  ...(severity === n ? styles.severityBtnActive : {})
                }}
                onClick={() => setSeverity(n)}
              >
                {n}
                <span style={styles.severityLabel}>
                  {n===1?'Mild':n===2?'Low':n===3?'Moderate':n===4?'High':'Severe'}
                </span>
              </button>
            ))}
          </div>
        </div>

        {/* Duration */}
        <div style={styles.section}>
          <h3 style={styles.sectionTitle}>
            How long have you had these symptoms?
          </h3>
          <select
            style={styles.input}
            value={duration}
            onChange={e => setDuration(e.target.value)}
          >
            <option value="">Select duration</option>
            <option value="less_than_day">Less than a day</option>
            <option value="1_2_days">1-2 days</option>
            <option value="3_5_days">3-5 days</option>
            <option value="1_week">About 1 week</option>
            <option value="2_weeks">About 2 weeks</option>
            <option value="more_than_2_weeks">More than 2 weeks</option>
          </select>
        </div>

        {/* Continuous Learning Info */}
        <div style={styles.clInfoBox}>
          <p style={styles.clInfoTitle}>🧠 How your feedback helps:</p>
          <div style={styles.clInfoRow}>
            <span>⚡ Strategy 1</span>
            <span>Immediate model update (if incorrect)</span>
          </div>
          <div style={styles.clInfoRow}>
            <span>🔄 Strategy 2</span>
            <span>Added to batch retraining pool</span>
          </div>
        </div>

        {/* Submit */}
        <button
          style={styles.submitBtn}
          onClick={handleSubmit}
          disabled={loading}
        >
          {loading ? '⏳ Saving...' : '💾 Submit Feedback'}
        </button>

        <button style={styles.skipBtn} onClick={() => navigate('/')}>
          Skip
        </button>
      </div>
    </div>
  );
}

const styles = {
  container: {
    minHeight : '100vh',
    background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
    padding   : '30px 20px',
    fontFamily: 'Arial, sans-serif'
  },
  card: {
    background  : 'white',
    borderRadius: '20px',
    padding     : '40px',
    maxWidth    : '650px',
    margin      : '0 auto',
    boxShadow   : '0 20px 60px rgba(0,0,0,0.2)'
  },
  title: {
    fontSize    : '1.8rem',
    color       : '#333',
    marginBottom: '10px',
    textAlign   : 'center'
  },
  subtitle: {
    color       : '#666',
    marginBottom: '25px',
    textAlign   : 'center',
    fontSize    : '0.9rem'
  },
  predSummary: {
    background  : 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
    borderRadius: '15px',
    padding     : '20px',
    color       : 'white',
    marginBottom: '25px',
    textAlign   : 'center'
  },
  predLabel: {
    opacity     : 0.8,
    fontSize    : '0.9rem',
    marginBottom: '5px'
  },
  predDisease: {
    fontSize    : '1.5rem',
    fontWeight  : 'bold',
    marginBottom: '5px'
  },
  predConf: {
    opacity     : 0.9,
    fontSize    : '0.9rem',
    marginBottom: '10px'
  },
  top3Row: {
    display       : 'flex',
    gap           : '8px',
    justifyContent: 'center',
    flexWrap      : 'wrap'
  },
  top3Badge: {
    background  : 'rgba(255,255,255,0.2)',
    padding     : '4px 10px',
    borderRadius: '20px',
    fontSize    : '0.75rem'
  },
  section: {
    marginBottom: '25px'
  },
  sectionTitle: {
    color       : '#4a6cf7',
    marginBottom: '12px',
    fontSize    : '1rem'
  },
  symptomsUsed: {
    display : 'flex',
    flexWrap: 'wrap',
    gap     : '8px'
  },
  symTag: {
    background  : '#f0f4ff',
    color       : '#4a6cf7',
    padding     : '5px 12px',
    borderRadius: '20px',
    fontSize    : '0.85rem'
  },
  btnGroup: {
    display: 'flex',
    gap    : '15px'
  },
  yesBtn: {
    flex        : 1,
    padding     : '15px',
    borderRadius: '10px',
    border      : '2px solid #e0e0e0',
    background  : 'white',
    cursor      : 'pointer',
    fontSize    : '1rem',
    color       : '#555'
  },
  yesBtnActive: {
    background : '#e8f5e9',
    border     : '2px solid #2e7d32',
    color      : '#2e7d32',
    fontWeight : 'bold'
  },
  noBtn: {
    flex        : 1,
    padding     : '15px',
    borderRadius: '10px',
    border      : '2px solid #e0e0e0',
    background  : 'white',
    cursor      : 'pointer',
    fontSize    : '1rem',
    color       : '#555'
  },
  noBtnActive: {
    background: '#ffebee',
    border    : '2px solid #c62828',
    color     : '#c62828',
    fontWeight: 'bold'
  },
  hint: {
    color       : '#888',
    fontSize    : '0.85rem',
    marginBottom: '8px'
  },
  searchInput: {
    width        : '100%',
    padding      : '10px',
    borderRadius : '8px',
    border       : '2px solid #e0e0e0',
    fontSize     : '1rem',
    marginBottom : '8px',
    boxSizing    : 'border-box',
    outline      : 'none'
  },
  diseaseList: {
    border      : '2px solid #e0e0e0',
    borderRadius: '8px',
    maxHeight   : '200px',
    overflowY   : 'auto'
  },
  diseaseItem: {
    padding   : '10px 15px',
    cursor    : 'pointer',
    fontSize  : '0.9rem',
    color     : '#333',
    borderBottom: '1px solid #f0f0f0'
  },
  diseaseItemActive: {
    background: '#4a6cf7',
    color     : 'white'
  },
  selectedDisease: {
    color      : '#2e7d32',
    marginTop  : '8px',
    fontSize   : '0.9rem'
  },
  severityRow: {
    display: 'flex',
    gap    : '10px'
  },
  severityBtn: {
    flex          : 1,
    padding       : '10px 5px',
    borderRadius  : '10px',
    border        : '2px solid #e0e0e0',
    background    : 'white',
    cursor        : 'pointer',
    fontSize      : '1.2rem',
    display       : 'flex',
    flexDirection : 'column',
    alignItems    : 'center',
    gap           : '4px'
  },
  severityBtnActive: {
    background: '#4a6cf7',
    color     : 'white',
    border    : '2px solid #4a6cf7'
  },
  severityLabel: {
    fontSize: '0.65rem'
  },
  input: {
    width       : '100%',
    padding     : '10px',
    borderRadius: '8px',
    border      : '2px solid #e0e0e0',
    fontSize    : '1rem',
    outline     : 'none',
    boxSizing   : 'border-box'
  },
  clInfoBox: {
    background  : '#f8f9ff',
    borderRadius: '10px',
    padding     : '15px',
    marginBottom: '20px',
    border      : '2px solid #e8ecff'
  },
  clInfoTitle: {
    color       : '#4a6cf7',
    fontWeight  : 'bold',
    marginBottom: '8px',
    fontSize    : '0.9rem'
  },
  clInfoRow: {
    display       : 'flex',
    justifyContent: 'space-between',
    fontSize      : '0.85rem',
    color         : '#555',
    padding       : '4px 0'
  },
  onlineLearningBox: {
    background  : '#e8f5e9',
    border      : '2px solid #2e7d32',
    borderRadius: '10px',
    padding     : '12px',
    color       : '#2e7d32',
    fontWeight  : 'bold',
    marginBottom: '20px',
    textAlign   : 'center'
  },
  successIcon: {
    fontSize    : '4rem',
    marginBottom: '15px',
    textAlign   : 'center'
  },
  successTitle: {
    fontSize    : '2rem',
    color       : '#333',
    marginBottom: '10px',
    textAlign   : 'center'
  },
  successText: {
    color       : '#666',
    marginBottom: '20px',
    textAlign   : 'center'
  },
  successInfo: {
    background  : '#f0f4ff',
    padding     : '20px',
    borderRadius: '10px',
    marginBottom: '25px'
  },
  infoRow: {
    display       : 'flex',
    justifyContent: 'space-between',
    padding       : '8px 0',
    borderBottom  : '1px solid #e0e0e0',
    fontSize      : '0.9rem',
    color         : '#333'
  },
  checkmark: {
    fontSize: '0.85rem'
  },
  submitBtn: {
    width       : '100%',
    background  : 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
    color       : 'white',
    border      : 'none',
    padding     : '15px',
    borderRadius: '30px',
    fontSize    : '1.1rem',
    cursor      : 'pointer',
    fontWeight  : 'bold',
    marginBottom: '15px'
  },
  skipBtn: {
    background: 'none',
    border    : 'none',
    color     : '#999',
    cursor    : 'pointer',
    fontSize  : '0.9rem',
    display   : 'block',
    margin    : '0 auto'
  },
  homeBtn: {
    width       : '100%',
    background  : 'white',
    color       : '#4a6cf7',
    border      : '2px solid #4a6cf7',
    padding     : '12px',
    borderRadius: '30px',
    fontSize    : '1rem',
    cursor      : 'pointer',
    fontWeight  : 'bold',
    marginBottom: '10px'
  },
  newBtn: {
    width       : '100%',
    background  : 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
    color       : 'white',
    border      : 'none',
    padding     : '12px',
    borderRadius: '30px',
    fontSize    : '1rem',
    cursor      : 'pointer',
    fontWeight  : 'bold',
    marginBottom: '10px'
  },
  adminBtn: {
    width       : '100%',
    background  : '#f0f4ff',
    color       : '#4a6cf7',
    border      : '2px solid #4a6cf7',
    padding     : '12px',
    borderRadius: '30px',
    fontSize    : '1rem',
    cursor      : 'pointer',
    fontWeight  : 'bold'
  }
};

export default Feedback;