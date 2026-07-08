// import React, { useState } from 'react';
// import { useNavigate } from 'react-router-dom';
// import axios from 'axios';

// const SYMPTOMS = [
//   "fever", "cough", "headache", "vomiting", "nausea",
//   "fatigue", "dizziness", "chest pain", "shortness of breath",
//   "back pain", "abdominal pain", "diarrhea", "constipation",
//   "skin rash", "joint pain", "muscle pain", "sore throat",
//   "runny nose", "nasal congestion", "loss of appetite",
//   "weight loss", "sweating", "chills", "anxiety",
//   "depression", "insomnia", "blurred vision", "ear pain",
//   "neck pain", "ache all over"
// ];

// function Predict() {
//   const navigate = useNavigate();
//   const [selectedSymptoms, setSelectedSymptoms] = useState([]);
//   const [profile, setProfile] = useState({
//     age: '', gender: '0', bmi: '', smoker: '0', alcohol_use: '0'
//   });
//   const [loading, setLoading]       = useState(false);
//   const [error, setError]           = useState('');
//   const [nlpText, setNlpText]       = useState('');
//   const [nlpLoading, setNlpLoading] = useState(false);
//   const [nlpMessage, setNlpMessage] = useState('');

//   const toggleSymptom = (symptom) => {
//     setSelectedSymptoms(prev =>
//       prev.includes(symptom)
//         ? prev.filter(s => s !== symptom)
//         : [...prev, symptom]
//     );
//   };

//   // NLP extraction
//   const handleNLPExtract = async () => {
//     if (!nlpText.trim()) {
//       setNlpMessage('Please type your symptoms first!');
//       return;
//     }
//     setNlpLoading(true);
//     setNlpMessage('');
//     try {
//       const response = await axios.post(
//         'http://localhost:8000/api/extract-symptoms',
//         { text: nlpText }
//       );
//       const extracted = response.data.extracted_symptoms;
//       if (extracted.length === 0) {
//         setNlpMessage('No symptoms found. Try different words or select manually below.');
//       } else {
//         // Auto select extracted symptoms
//         setSelectedSymptoms(prev => {
//           const combined = [...new Set([...prev, ...extracted])];
//           return combined;
//         });
//         setNlpMessage(`✅ Found ${extracted.length} symptoms: ${extracted.join(', ')}`);
//       }
//     } catch (err) {
//       setNlpMessage('Error extracting symptoms. Please select manually.');
//     } finally {
//       setNlpLoading(false);
//     }
//   };

//   const handleSubmit = async () => {
//     if (selectedSymptoms.length === 0) {
//       setError('Please select at least one symptom!');
//       return;
//     }
//     if (!profile.age || !profile.bmi) {
//       setError('Please fill in age and BMI!');
//       return;
//     }
//     setLoading(true);
//     setError('');
//     try {
//       const response = await axios.post('http://localhost:8000/api/predict', {
//         symptoms    : selectedSymptoms,
//         age         : parseInt(profile.age),
//         gender      : parseInt(profile.gender),
//         bmi         : parseFloat(profile.bmi),
//         smoker      : parseInt(profile.smoker),
//         alcohol_use : parseInt(profile.alcohol_use)
//       });
//       localStorage.setItem('prediction_result', JSON.stringify(response.data));
//       localStorage.setItem('user_input', JSON.stringify({
//         symptoms: selectedSymptoms,
//         ...profile
//       }));
//       navigate('/result');
//     } catch (err) {
//       setError('Something went wrong! Make sure backend is running.');
//     } finally {
//       setLoading(false);
//     }
//   };

//   return (
//     <div style={styles.container}>
//       <div style={styles.card}>
//         <h2 style={styles.title}>🔬 Enter Your Symptoms</h2>

//         {/* NLP Input Section */}
//         <div style={styles.nlpSection}>
//           <h3 style={styles.sectionTitle}>
//             💬 Describe your symptoms in your own words
//           </h3>
//           <p style={styles.nlpHint}>
//             Type naturally — our AI will extract your symptoms automatically!
//           </p>
//           <textarea
//             style={styles.textarea}
//             placeholder='Example: "I have been feeling feverish with a bad headache and vomiting since yesterday..."'
//             value={nlpText}
//             onChange={e => setNlpText(e.target.value)}
//             rows={4}
//           />
//           <button
//             style={styles.extractBtn}
//             onClick={handleNLPExtract}
//             disabled={nlpLoading}
//           >
//             {nlpLoading ? '⏳ Extracting...' : '🧠 Extract Symptoms'}
//           </button>
//           {nlpMessage && (
//             <p style={{
//               ...styles.nlpMessage,
//               color: nlpMessage.startsWith('✅') ? '#2e7d32' : '#e65100'
//             }}>
//               {nlpMessage}
//             </p>
//           )}
//         </div>

//         {/* Divider */}
//         <div style={styles.divider}>
//           <span style={styles.dividerText}>
//             OR select symptoms manually
//           </span>
//         </div>

//         {/* Symptom Selection */}
//         <div style={styles.section}>
//           <h3 style={styles.sectionTitle}>
//             Select Symptoms
//             <span style={styles.badge}>{selectedSymptoms.length} selected</span>
//           </h3>
//           <div style={styles.symptomsGrid}>
//             {SYMPTOMS.map(symptom => (
//               <button
//                 key={symptom}
//                 style={{
//                   ...styles.symptomBtn,
//                   ...(selectedSymptoms.includes(symptom)
//                     ? styles.symptomBtnActive : {})
//                 }}
//                 onClick={() => toggleSymptom(symptom)}
//               >
//                 {symptom}
//               </button>
//             ))}
//           </div>
//         </div>

//         {/* Health Profile */}
//         <div style={styles.section}>
//           <h3 style={styles.sectionTitle}>👤 Health Profile</h3>
//           <div style={styles.profileGrid}>
//             <div style={styles.inputGroup}>
//               <label style={styles.label}>Age</label>
//               <input
//                 style={styles.input}
//                 type="number"
//                 placeholder="Enter age"
//                 value={profile.age}
//                 onChange={e => setProfile({...profile, age: e.target.value})}
//               />
//             </div>
//             <div style={styles.inputGroup}>
//               <label style={styles.label}>Gender</label>
//               <select
//                 style={styles.input}
//                 value={profile.gender}
//                 onChange={e => setProfile({...profile, gender: e.target.value})}
//               >
//                 <option value="0">Male</option>
//                 <option value="1">Female</option>
//               </select>
//             </div>
//             <div style={styles.inputGroup}>
//               <label style={styles.label}>BMI</label>
//               <input
//                 style={styles.input}
//                 type="number"
//                 placeholder="Enter BMI"
//                 value={profile.bmi}
//                 onChange={e => setProfile({...profile, bmi: e.target.value})}
//               />
//             </div>
//             <div style={styles.inputGroup}>
//               <label style={styles.label}>Smoker</label>
//               <select
//                 style={styles.input}
//                 value={profile.smoker}
//                 onChange={e => setProfile({...profile, smoker: e.target.value})}
//               >
//                 <option value="0">No</option>
//                 <option value="1">Yes</option>
//               </select>
//             </div>
//             <div style={styles.inputGroup}>
//               <label style={styles.label}>Alcohol Use</label>
//               <select
//                 style={styles.input}
//                 value={profile.alcohol_use}
//                 onChange={e => setProfile({...profile, alcohol_use: e.target.value})}
//               >
//                 <option value="0">No</option>
//                 <option value="1">Yes</option>
//               </select>
//             </div>
//           </div>
//         </div>

//         {error && <p style={styles.error}>{error}</p>}

//         <button
//           style={styles.submitBtn}
//           onClick={handleSubmit}
//           disabled={loading}
//         >
//           {loading ? '⏳ Analyzing...' : '🔍 Get Prediction →'}
//         </button>
//       </div>
//     </div>
//   );
// }

// const styles = {
//   container: {
//     minHeight: '100vh',
//     background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
//     padding: '30px 20px',
//     fontFamily: 'Arial, sans-serif'
//   },
//   card: {
//     background: 'white',
//     borderRadius: '20px',
//     padding: '40px',
//     maxWidth: '800px',
//     margin: '0 auto',
//     boxShadow: '0 20px 60px rgba(0,0,0,0.2)'
//   },
//   title: {
//     fontSize: '1.8rem',
//     color: '#333',
//     marginBottom: '30px',
//     textAlign: 'center'
//   },
//   nlpSection: {
//     background: '#f8f9ff',
//     borderRadius: '15px',
//     padding: '25px',
//     marginBottom: '25px',
//     border: '2px solid #e8ecff'
//   },
//   nlpHint: {
//     color: '#888',
//     fontSize: '0.85rem',
//     marginBottom: '12px'
//   },
//   textarea: {
//     width: '100%',
//     padding: '12px',
//     borderRadius: '10px',
//     border: '2px solid #e0e0e0',
//     fontSize: '0.95rem',
//     fontFamily: 'Arial, sans-serif',
//     resize: 'vertical',
//     outline: 'none',
//     boxSizing: 'border-box',
//     marginBottom: '12px'
//   },
//   extractBtn: {
//     background: '#4a6cf7',
//     color: 'white',
//     border: 'none',
//     padding: '10px 25px',
//     borderRadius: '20px',
//     fontSize: '0.95rem',
//     cursor: 'pointer',
//     fontWeight: 'bold'
//   },
//   nlpMessage: {
//     marginTop: '10px',
//     fontSize: '0.9rem',
//     fontWeight: 'bold'
//   },
//   divider: {
//     textAlign: 'center',
//     position: 'relative',
//     marginBottom: '25px'
//   },
//   dividerText: {
//     background: 'white',
//     padding: '0 15px',
//     color: '#999',
//     fontSize: '0.9rem',
//     position: 'relative',
//     zIndex: 1
//   },
//   section: {
//     marginBottom: '30px'
//   },
//   sectionTitle: {
//     color: '#4a6cf7',
//     marginBottom: '15px',
//     display: 'flex',
//     alignItems: 'center',
//     gap: '10px'
//   },
//   badge: {
//     background: '#4a6cf7',
//     color: 'white',
//     padding: '2px 10px',
//     borderRadius: '20px',
//     fontSize: '0.8rem'
//   },
//   symptomsGrid: {
//     display: 'flex',
//     flexWrap: 'wrap',
//     gap: '10px'
//   },
//   symptomBtn: {
//     padding: '8px 16px',
//     borderRadius: '20px',
//     border: '2px solid #e0e0e0',
//     background: 'white',
//     cursor: 'pointer',
//     fontSize: '0.85rem',
//     color: '#555'
//   },
//   symptomBtnActive: {
//     background: '#4a6cf7',
//     color: 'white',
//     border: '2px solid #4a6cf7'
//   },
//   profileGrid: {
//     display: 'grid',
//     gridTemplateColumns: '1fr 1fr',
//     gap: '15px'
//   },
//   inputGroup: {
//     display: 'flex',
//     flexDirection: 'column',
//     gap: '5px'
//   },
//   label: {
//     color: '#555',
//     fontSize: '0.9rem',
//     fontWeight: 'bold'
//   },
//   input: {
//     padding: '10px',
//     borderRadius: '8px',
//     border: '2px solid #e0e0e0',
//     fontSize: '1rem',
//     outline: 'none'
//   },
//   error: {
//     color: 'red',
//     textAlign: 'center',
//     marginBottom: '15px'
//   },
//   submitBtn: {
//     width: '100%',
//     background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
//     color: 'white',
//     border: 'none',
//     padding: '15px',
//     borderRadius: '30px',
//     fontSize: '1.1rem',
//     cursor: 'pointer',
//     fontWeight: 'bold'
//   }
// };

// export default Predict;


import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';

const SYMPTOMS = [
  "fever", "cough", "headache", "vomiting", "nausea",
  "fatigue", "dizziness", "chest pain", "shortness of breath",
  "back pain", "abdominal pain", "diarrhea", "constipation",
  "skin rash", "joint pain", "muscle pain", "sore throat",
  "runny nose", "nasal congestion", "loss of appetite",
  "weight loss", "sweating", "chills", "anxiety",
  "depression", "insomnia", "blurred vision", "ear pain",
  "neck pain", "ache all over"
];

function Predict() {
  const navigate = useNavigate();
  const [selectedSymptoms, setSelectedSymptoms] = useState([]);
  const [profile, setProfile] = useState({
    age: '', gender: '0', bmi: '', smoker: '0', alcohol_use: '0'
  });
  const [loading, setLoading]         = useState(false);
  const [error, setError]             = useState('');
  const [nlpText, setNlpText]         = useState('');
  const [nlpLoading, setNlpLoading]   = useState(false);
  const [nlpMessage, setNlpMessage]   = useState('');
  const [reportStatus, setReportStatus] = useState('');
  const [reportFlags, setReportFlags]   = useState([]);

  const toggleSymptom = (symptom) => {
    setSelectedSymptoms(prev =>
      prev.includes(symptom)
        ? prev.filter(s => s !== symptom)
        : [...prev, symptom]
    );
  };

  // NLP extraction
  const handleNLPExtract = async () => {
    if (!nlpText.trim()) {
      setNlpMessage('Please type your symptoms first!');
      return;
    }
    setNlpLoading(true);
    setNlpMessage('');
    try {
      const response = await axios.post(
        'http://localhost:8000/api/extract-symptoms',
        { text: nlpText }
      );
      const extracted = response.data.extracted_symptoms;
      if (extracted.length === 0) {
        setNlpMessage('No symptoms found. Try different words or select manually below.');
      } else {
        setSelectedSymptoms(prev => {
          const combined = [...new Set([...prev, ...extracted])];
          return combined;
        });
        // setNlpMessage(`✅ Found ${extracted.length} symptoms: ${extracted.join(', ')}`);
        const stage1 = response.data.stage1_tfidf || [];
        const stage2 = response.data.stage2_llama || [];
        setNlpMessage(
          `✅ Found ${extracted.length} symptoms total\n` +
          `Stage 1 (TF-IDF): ${stage1.length > 0 ? stage1.join(', ') : 'none'}\n` +
          `Stage 2 (LLaMA): ${stage2.length > 0 ? stage2.join(', ') : 'none added'}`
        );
      }
    } catch (err) {
      setNlpMessage('Error extracting symptoms. Please select manually.');
    } finally {
      setNlpLoading(false);
    }
  };

  // Medical report upload
  const handleReportUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    const formData = new FormData();
    formData.append('file', file);

    setReportStatus('⏳ Uploading and analyzing report...');
    setReportFlags([]);

    try {
      const response = await axios.post(
        'http://localhost:8000/api/upload-report',
        formData,
        { headers: { 'Content-Type': 'multipart/form-data' } }
      );
      const data = response.data;
      if (data.status === 'success') {
        setReportStatus(`✅ Report uploaded: ${data.filename}`);
        setReportFlags(data.abnormal_flags || []);
      } else {
        setReportStatus('❌ ' + data.message);
      }
    } catch (err) {
      setReportStatus('❌ Failed to upload report. Try again.');
    }
  };

  const handleSubmit = async () => {
    if (selectedSymptoms.length === 0) {
      setError('Please select at least one symptom!');
      return;
    }
    if (!profile.age || !profile.bmi) {
      setError('Please fill in age and BMI!');
      return;
    }
    setLoading(true);
    setError('');
    try {
      const response = await axios.post('http://localhost:8000/api/predict', {
        symptoms    : selectedSymptoms,
        age         : parseInt(profile.age),
        gender      : parseInt(profile.gender),
        bmi         : parseFloat(profile.bmi),
        smoker      : parseInt(profile.smoker),
        alcohol_use : parseInt(profile.alcohol_use)
      });
      localStorage.setItem('prediction_result', JSON.stringify(response.data));
      localStorage.setItem('user_input', JSON.stringify({
        symptoms: selectedSymptoms,
        ...profile
      }));
      navigate('/result');
    } catch (err) {
      setError('Something went wrong! Make sure backend is running.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={styles.container}>
      <div style={styles.card}>
        <h2 style={styles.title}>🔬 Enter Your Symptoms</h2>

        {/* NLP Input Section */}
        <div style={styles.nlpSection}>
          <h3 style={styles.sectionTitle}>
            💬 Describe your symptoms in your own words
          </h3>
          <p style={styles.nlpHint}>
            Type naturally — our AI will extract your symptoms automatically!
          </p>
          <textarea
            style={styles.textarea}
            placeholder='Example: "I have been feeling feverish with a bad headache and vomiting since yesterday..."'
            value={nlpText}
            onChange={e => setNlpText(e.target.value)}
            rows={4}
          />
          <button
            style={styles.extractBtn}
            onClick={handleNLPExtract}
            disabled={nlpLoading}
          >
            {nlpLoading ? '⏳ Extracting...' : '🧠 Extract Symptoms'}
          </button>
          {nlpMessage && (
            <p style={{
              ...styles.nlpMessage,
              color: nlpMessage.startsWith('✅') ? '#2e7d32' : '#e65100'
            }}>
              {nlpMessage}
            </p>
          )}
        </div>

        {/* Divider */}
        <div style={styles.divider}>
          <span style={styles.dividerText}>OR select symptoms manually</span>
        </div>

        {/* Symptom Selection */}
        <div style={styles.section}>
          <h3 style={styles.sectionTitle}>
            Select Symptoms
            <span style={styles.badge}>{selectedSymptoms.length} selected</span>
          </h3>
          <div style={styles.symptomsGrid}>
            {SYMPTOMS.map(symptom => (
              <button
                key={symptom}
                style={{
                  ...styles.symptomBtn,
                  ...(selectedSymptoms.includes(symptom)
                    ? styles.symptomBtnActive : {})
                }}
                onClick={() => toggleSymptom(symptom)}
              >
                {symptom}
              </button>
            ))}
          </div>
        </div>

        {/* Health Profile */}
        <div style={styles.section}>
          <h3 style={styles.sectionTitle}>👤 Health Profile</h3>
          <div style={styles.profileGrid}>
            <div style={styles.inputGroup}>
              <label style={styles.label}>Age</label>
              <input
                style={styles.input}
                type="number"
                placeholder="Enter age"
                value={profile.age}
                onChange={e => setProfile({...profile, age: e.target.value})}
              />
            </div>
            <div style={styles.inputGroup}>
              <label style={styles.label}>Gender</label>
              <select
                style={styles.input}
                value={profile.gender}
                onChange={e => setProfile({...profile, gender: e.target.value})}
              >
                <option value="0">Male</option>
                <option value="1">Female</option>
              </select>
            </div>
            <div style={styles.inputGroup}>
              <label style={styles.label}>BMI</label>
              <input
                style={styles.input}
                type="number"
                placeholder="Enter BMI"
                value={profile.bmi}
                onChange={e => setProfile({...profile, bmi: e.target.value})}
              />
            </div>
            <div style={styles.inputGroup}>
              <label style={styles.label}>Smoker</label>
              <select
                style={styles.input}
                value={profile.smoker}
                onChange={e => setProfile({...profile, smoker: e.target.value})}
              >
                <option value="0">No</option>
                <option value="1">Yes</option>
              </select>
            </div>
            <div style={styles.inputGroup}>
              <label style={styles.label}>Alcohol Use</label>
              <select
                style={styles.input}
                value={profile.alcohol_use}
                onChange={e => setProfile({...profile, alcohol_use: e.target.value})}
              >
                <option value="0">No</option>
                <option value="1">Yes</option>
              </select>
            </div>
          </div>
        </div>

        {/* Medical Report Upload */}
        <div style={styles.reportSection}>
          <h3 style={styles.sectionTitle}>📄 Upload Medical Report (Optional)</h3>
          <p style={styles.nlpHint}>
            Upload your recent medical report PDF for more personalized AI recommendations
          </p>
          <input
            type="file"
            accept=".pdf"
            onChange={handleReportUpload}
            style={styles.fileInput}
          />
          {reportStatus && (
            <p style={{
              ...styles.nlpMessage,
              color: reportStatus.startsWith('✅') ? '#2e7d32' :
                     reportStatus.startsWith('❌') ? '#c62828' : '#e65100'
            }}>
              {reportStatus}
            </p>
          )}
          {reportFlags.length > 0 && (
            <div style={styles.flagsContainer}>
              <p style={styles.flagsTitle}>📊 Report Analysis:</p>
              {reportFlags.map((flag, i) => (
                <div key={i} style={{
                  ...styles.flagItem,
                  background: flag.startsWith('⚠️') ? '#fff3e0' : '#e8f5e9',
                  color     : flag.startsWith('⚠️') ? '#e65100' : '#2e7d32'
                }}>
                  {flag}
                </div>
              ))}
            </div>
          )}
        </div>

        {error && <p style={styles.error}>{error}</p>}

        <button
          style={styles.submitBtn}
          onClick={handleSubmit}
          disabled={loading}
        >
          {loading ? '⏳ Analyzing...' : '🔍 Get Prediction →'}
        </button>
      </div>
    </div>
  );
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
  title: {
    fontSize: '1.8rem',
    color: '#333',
    marginBottom: '30px',
    textAlign: 'center'
  },
  nlpSection: {
    background: '#f8f9ff',
    borderRadius: '15px',
    padding: '25px',
    marginBottom: '25px',
    border: '2px solid #e8ecff'
  },
  nlpHint: {
    color: '#888',
    fontSize: '0.85rem',
    marginBottom: '12px'
  },
  textarea: {
    width: '100%',
    padding: '12px',
    borderRadius: '10px',
    border: '2px solid #e0e0e0',
    fontSize: '0.95rem',
    fontFamily: 'Arial, sans-serif',
    resize: 'vertical',
    outline: 'none',
    boxSizing: 'border-box',
    marginBottom: '12px'
  },
  extractBtn: {
    background: '#4a6cf7',
    color: 'white',
    border: 'none',
    padding: '10px 25px',
    borderRadius: '20px',
    fontSize: '0.95rem',
    cursor: 'pointer',
    fontWeight: 'bold'
  },
  nlpMessage: {
    marginTop: '10px',
    fontSize: '0.9rem',
    fontWeight: 'bold'
  },
  divider: {
    textAlign: 'center',
    position: 'relative',
    marginBottom: '25px'
  },
  dividerText: {
    background: 'white',
    padding: '0 15px',
    color: '#999',
    fontSize: '0.9rem',
    position: 'relative',
    zIndex: 1
  },
  section: {
    marginBottom: '30px'
  },
  sectionTitle: {
    color: '#4a6cf7',
    marginBottom: '15px',
    display: 'flex',
    alignItems: 'center',
    gap: '10px'
  },
  badge: {
    background: '#4a6cf7',
    color: 'white',
    padding: '2px 10px',
    borderRadius: '20px',
    fontSize: '0.8rem'
  },
  symptomsGrid: {
    display: 'flex',
    flexWrap: 'wrap',
    gap: '10px'
  },
  symptomBtn: {
    padding: '8px 16px',
    borderRadius: '20px',
    border: '2px solid #e0e0e0',
    background: 'white',
    cursor: 'pointer',
    fontSize: '0.85rem',
    color: '#555'
  },
  symptomBtnActive: {
    background: '#4a6cf7',
    color: 'white',
    border: '2px solid #4a6cf7'
  },
  profileGrid: {
    display: 'grid',
    gridTemplateColumns: '1fr 1fr',
    gap: '15px'
  },
  inputGroup: {
    display: 'flex',
    flexDirection: 'column',
    gap: '5px'
  },
  label: {
    color: '#555',
    fontSize: '0.9rem',
    fontWeight: 'bold'
  },
  input: {
    padding: '10px',
    borderRadius: '8px',
    border: '2px solid #e0e0e0',
    fontSize: '1rem',
    outline: 'none'
  },
  reportSection: {
    background   : '#f0fff4',
    borderRadius : '15px',
    padding      : '25px',
    marginBottom : '25px',
    border       : '2px solid #c8e6c9'
  },
  fileInput: {
    padding      : '10px',
    borderRadius : '8px',
    border       : '2px solid #e0e0e0',
    width        : '100%',
    marginBottom : '10px',
    boxSizing    : 'border-box',
    cursor       : 'pointer'
  },
  flagsContainer: {
    marginTop    : '12px',
    display      : 'flex',
    flexDirection: 'column',
    gap          : '6px'
  },
  flagsTitle: {
    color        : '#555',
    fontWeight   : 'bold',
    marginBottom : '5px',
    fontSize     : '0.9rem'
  },
  flagItem: {
    padding      : '8px 12px',
    borderRadius : '8px',
    fontSize     : '0.85rem',
    fontWeight   : 'bold'
  },
  error: {
    color: 'red',
    textAlign: 'center',
    marginBottom: '15px'
  },
  submitBtn: {
    width: '100%',
    background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
    color: 'white',
    border: 'none',
    padding: '15px',
    borderRadius: '30px',
    fontSize: '1.1rem',
    cursor: 'pointer',
    fontWeight: 'bold'
  }
};

export default Predict;