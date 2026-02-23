const menuBtn = document.querySelector('.menu-btn');
const nav = document.querySelector('.site-nav');
const leadForm = document.querySelector('#lead-form');
const formStatus = document.querySelector('#form-status');

menuBtn?.addEventListener('click', () => {
  nav?.classList.toggle('open');
});

leadForm?.addEventListener('submit', async (event) => {
  event.preventDefault();

  const formData = new FormData(leadForm);
  const payload = {
    name: String(formData.get('name') || '').trim(),
    email: String(formData.get('email') || '').trim(),
    serviceArea: String(formData.get('serviceArea') || '').trim(),
  };

  if (!payload.name || !payload.email || !payload.serviceArea) {
    if (formStatus) {
      formStatus.textContent = 'Please complete all fields.';
      formStatus.className = 'form-status error';
    }
    return;
  }

  if (formStatus) {
    formStatus.textContent = 'Submitting...';
    formStatus.className = 'form-status';
  }

  try {
    const response = await fetch('/api/leads', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(payload),
    });

    const result = await response.json();

    if (!response.ok) {
      throw new Error(result.error || 'Failed to submit form.');
    }

    leadForm.reset();
    if (formStatus) {
      formStatus.textContent = 'Thanks! Your request was saved. We will contact you soon.';
      formStatus.className = 'form-status success';
    }
  } catch (error) {
    if (formStatus) {
      formStatus.textContent = error.message || 'There was a problem submitting your request.';
      formStatus.className = 'form-status error';
    }
  }
});
