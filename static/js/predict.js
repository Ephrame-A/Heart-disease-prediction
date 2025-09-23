document.addEventListener('DOMContentLoaded', function(){
  const form = document.getElementById('predict-form')
  const ynBtns = document.querySelectorAll('.yn-btn')
  const result = document.getElementById('result')
  const resultBar = document.getElementById('result-bar')
  const resultLabel = document.getElementById('result-label')

  const fieldValues = {}

  ynBtns.forEach(b => {
    b.addEventListener('click', () => {
      const field = b.dataset.field
      const value = b.dataset.value
      fieldValues[field] = value
      // toggle active state
      document.querySelectorAll(`button[data-field="${field}"]`).forEach(btn=>btn.classList.add('inactive'))
      b.classList.remove('inactive')
    })
  })

  form.addEventListener('submit', async (e) => {
    e.preventDefault()
    const age = document.getElementById('Age').value
    fieldValues['Age'] = age

    // ensure all fields present - default 0
    const payload = new URLSearchParams()
    // binary fields: list from dataset except Age
    const binary = ['Chest_Pain','Shortness_of_Breath','Fatigue','Palpitations','Dizziness','Swelling','Pain_Arms_Jaw_Back','Cold_Sweats_Nausea','High_BP','High_Cholesterol','Diabetes','Smoking','Obesity','Sedentary_Lifestyle','Family_History','Chronic_Stress','Gender']
    binary.forEach(k => payload.append(k, fieldValues[k] ? fieldValues[k] : 0))
    payload.append('Age', fieldValues['Age'])

    const res = await fetch('/api/predict/', {method:'POST', body: payload})
    const j = await res.json()
    const prob = Math.round(j.probability * 10000) / 100
    resultBar.style.width = prob + '%'
    resultLabel.textContent = `${prob}% — ${j.label}`
    result.hidden = false
  })
})
