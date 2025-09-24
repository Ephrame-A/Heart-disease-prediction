
document.addEventListener('DOMContentLoaded', function(){
  const form = document.getElementById('predict-form')
  const ynBtns = document.querySelectorAll('.yn-btn')
  const result = document.getElementById('result')
  const resultBar = document.getElementById('result-bar')
  const resultLabel = document.getElementById('result-label')

  const fieldValues = {}

  // list of binary fields (kept in sync with the template)
  const binary = ['Chest_Pain','Shortness_of_Breath','Fatigue','Palpitations','Dizziness','Swelling','Pain_Arms_Jaw_Back','Cold_Sweats_Nausea','High_BP','High_Cholesterol','Diabetes','Smoking','Obesity','Sedentary_Lifestyle','Family_History','Chronic_Stress','Gender']
  // Set default value 0 ('No') for all binary fields
  binary.forEach(k => { fieldValues[k] = 0 })
  ynBtns.forEach(b => {
    b.addEventListener('click', () => {
      const field = b.dataset.field
      const value = b.dataset.value
      fieldValues[field] = Number(value)
      document.querySelectorAll(`button[data-field="${field}"]`).forEach(btn=>btn.classList.add('inactive'))
      b.classList.remove('inactive')
    })
  })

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

    // get CSRF token from the hidden input rendered by {% csrf_token %} (fallback to cookie)
    function getCookie(name) {
      const v = document.cookie.match('(^|;)\\s*' + name + '\\s*=\\s*([^;]+)')
      return v ? v.pop() : ''
    }
    const csrfInput = form.querySelector('input[name="csrfmiddlewaretoken"]')
    const csrftoken = csrfInput ? csrfInput.value : getCookie('csrftoken')

    try {
      const res = await fetch('/api/predict/', {
        method: 'POST',
        body: payload,
        credentials: 'same-origin',
        headers: {
          'X-CSRFToken': csrftoken,
          'Accept': 'application/json',
          'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8'
        }
      })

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
})
