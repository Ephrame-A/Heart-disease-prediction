document.addEventListener('DOMContentLoaded', function(){
  // Check if user is authenticated via Django session
  if (!window.djangoUserAuthenticated || window.djangoUserAuthenticated === 'false') {
    window.location.href = '/login/';
    return;
  }

  // User is authenticated, get JWT tokens for API calls
  let token = localStorage.getItem('access_token');
  
  if (!token) {
    // User is authenticated via Django but no JWT tokens - get them
    fetch('/api/tokens/', {
      method: 'GET',
      credentials: 'include', // Include cookies for session auth
      headers: { 
        'X-Requested-With': 'XMLHttpRequest'
      }
    }).then(response => {
      if (response.ok) {
        return response.json();
      }
      throw new Error('Failed to get tokens');
    }).then(data => {
      localStorage.setItem('access_token', data.access);
      localStorage.setItem('refresh_token', data.refresh);
      setupPredictionForm();
    }).catch(error => {
      console.error('Failed to get JWT tokens:', error);
      // Still setup the form, API calls will use session auth fallback
      setupPredictionForm();
    });
  } else if (token) {
    // Validate token
    fetch('/api/profile/', {
      headers: { 'Authorization': `Bearer ${token}` }
    }).then(response => {
      if (response.status === 401) {
        // Token invalid, try refresh
        const refreshToken = localStorage.getItem('refresh_token');
        if (refreshToken) {
          return fetch('/api/token/refresh/', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ refresh: refreshToken })
          }).then(refreshResponse => {
            if (refreshResponse.ok) {
              return refreshResponse.json().then(data => {
                localStorage.setItem('access_token', data.access);
                return true;
              });
            } else {
              throw new Error('Refresh failed');
            }
          });
        } else {
          throw new Error('No refresh token');
        }
      }
      return response.ok;
    }).catch(error => {
      console.error('Auth validation error:', error);
      localStorage.removeItem('access_token');
      localStorage.removeItem('refresh_token');
      if (!window.djangoUserAuthenticated) {
        window.location.href = '/login/';
        return;
      }
    }).then(isValid => {
      if (isValid !== true && !window.djangoUserAuthenticated) {
        return; // Already redirected
      }
      setupPredictionForm();
    });
  } else {
    // No token and not Django authenticated
    window.location.href = '/login/';
    return;
  }
});

function setupPredictionForm() {
  const form = document.getElementById('predict-form')
  const ynBtns = document.querySelectorAll('.yn-btn')
  const result = document.getElementById('result')
  const resultBar = document.getElementById('result-bar')
  const resultLabel = document.getElementById('result-label')
  const nextBtn = document.getElementById('next-btn')
  const prevBtn = document.getElementById('prev-btn')
  const submitBtn = document.getElementById('submit-btn')
  const progressFill = document.getElementById('progress-fill')
  const progressText = document.getElementById('progress-text')

  const fieldValues = {}
  let currentStep = 1
  const totalSteps = 4

  // list of binary fields (kept in sync with the template)
  const binary = ['Chest_Pain','Shortness_of_Breath','Fatigue','Palpitations','Dizziness','Swelling','Pain_Arms_Jaw_Back','Cold_Sweats_Nausea','High_BP','High_Cholesterol','Diabetes','Smoking','Obesity','Sedentary_Lifestyle','Family_History','Chronic_Stress','Gender']
  // Set default value 0 ('No') for all binary fields
  binary.forEach(k => { fieldValues[k] = 0 })

  function showStep(step) {
    document.querySelectorAll('.form-step').forEach(s => s.classList.remove('active'))
    document.querySelector(`.form-step[data-step="${step}"]`).classList.add('active')
    prevBtn.style.display = step > 1 ? 'inline-block' : 'none'
    nextBtn.style.display = step < totalSteps ? 'inline-block' : 'none'
    submitBtn.style.display = step === totalSteps ? 'inline-block' : 'none'
    updateProgress()
  }

  function updateProgress() {
    const progress = ((currentStep - 1) / (totalSteps - 1)) * 100
    progressFill.style.width = progress + '%'
    progressText.textContent = Math.round(progress) + '% Complete'
  }

  ynBtns.forEach(b => {
    b.addEventListener('click', () => {
      const field = b.dataset.field
      const value = b.dataset.value
      fieldValues[field] = Number(value)
      document.querySelectorAll(`button[data-field="${field}"]`).forEach(btn=>btn.classList.add('inactive'))
      b.classList.remove('inactive')
    })
  })

  nextBtn.addEventListener('click', () => {
    if (currentStep < totalSteps) {
      currentStep++
      showStep(currentStep)
    }
  })

  prevBtn.addEventListener('click', () => {
    if (currentStep > 1) {
      currentStep--
      showStep(currentStep)
    }
  })

  showStep(currentStep)

  form.addEventListener('submit', async (e) => {
    e.preventDefault()
    const age = document.getElementById('Age').value
    fieldValues['Age'] = age

    if (!age) {
      alert('Please enter your age before requesting a prediction.')
      return
    }

    const payload = new URLSearchParams()
    binary.forEach(k => payload.append(k, String(fieldValues[k])))
    payload.append('Age', String(fieldValues['Age']))

    console.log('Predict payload:', Object.fromEntries(payload.entries()))

    try {
      let token = localStorage.getItem('access_token');
      if (!token) {
        // Silently redirect to login
        window.location.href = '/login/';
        return;
      }

      const makeRequest = async (authToken) => {
        return await fetch('/api/predict/', {
          method: 'POST',
          body: payload,
          headers: {
            'Authorization': `Bearer ${authToken}`,
            'Accept': 'application/json',
            'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8'
          }
        });
      };

      let res = await makeRequest(token);

      // If token is expired, try to refresh it
      if (res.status === 401) {
        const refreshToken = localStorage.getItem('refresh_token');
        if (refreshToken) {
          try {
            const refreshRes = await fetch('/api/token/refresh/', {
              method: 'POST',
              headers: { 'Content-Type': 'application/json' },
              body: JSON.stringify({ refresh: refreshToken })
            });
            if (refreshRes.ok) {
              const refreshData = await refreshRes.json();
              localStorage.setItem('access_token', refreshData.access);
              token = refreshData.access;
              res = await makeRequest(token);
            } else {
              // Refresh failed, redirect to login
              localStorage.removeItem('access_token');
              localStorage.removeItem('refresh_token');
              window.location.href = '/login/';
              return;
            }
          } catch (error) {
            console.error('Token refresh error:', error);
            localStorage.removeItem('access_token');
            localStorage.removeItem('refresh_token');
            window.location.href = '/login/';
            return;
          }
        } else {
          window.location.href = '/login/';
          return;
        }
      }

      if (!res.ok) {
        const text = await res.text()
        console.error('Predict API error', res.status, text)
        alert('Prediction failed: ' + res.status + '\n' + (text.slice ? text.slice(0, 200) : text))
        return
      }

      // try to parse JSON, but handle HTML error pages gracefully
      const contentType = res.headers.get('Content-Type') || ''
      if (!contentType.includes('application/json')) {
        const text = await res.text()
        console.error('Predict API returned non-json:', text)
        alert('Prediction failed: server returned unexpected response')
        return
      }

      const j = await res.json()
      const prob = Math.round(j.probability * 10000) / 100
      resultBar.style.width = prob + '%'
      resultLabel.textContent = `${prob}% — ${j.label}`
      result.hidden = false
    } catch (err) {
      console.error('Network or parsing error', err)
      alert('Network error while requesting prediction')
    }
  })
}
