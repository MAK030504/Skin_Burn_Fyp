/**
 * Create the SRS stakeholder survey as a Google Form (22 questions, §2.8 / Appendix B).
 * Run once: Extensions → Apps Script in any Google Sheet, paste this file, Run createBurnSurvey.
 * Authorizes Forms + Drive; creates form in My Drive and logs URLs.
 */
function createBurnSurvey() {
  var form = FormApp.create('Burn Assessment Prototype — Stakeholder Requirements Survey');
  form.setDescription(
    'GIKI FYP research prototype (decision support, not a medical device). ' +
      'No patient identifiers or clinical photos. Optional anonymous role. ' +
      '~8–10 minutes. Results support Software Requirements Specification §2.8. ' +
      'Supervisors: Dr. Asad Mehmood, Dr. Hanif.'
  );
  form.setCollectEmail(false);
  form.setAllowResponseEdits(false);
  form.setShowLinkToRespondAgain(true);
  form.setProgressBar(true);
  form.setConfirmationMessage('Thank you. Your responses support our FYP requirements documentation.');

  // Section A
  form.addPageBreakItem().setTitle('Section A — Background').setHelpText('Your role and experience with burn documentation.');

  form.addMultipleChoiceItem()
    .setTitle('Role')
    .setChoiceValues([
      'Consultant / surgeon',
      'Medical officer / resident',
      'House officer (non-surgical)',
      'Medical student (clinical years)',
      'Nursing student / staff',
      'Other',
    ])
    .setRequired(true);

  var freq = ['Never', 'Rarely', 'Sometimes', 'Often', 'Very often'];
  form.addMultipleChoiceItem()
    .setTitle('Have you participated in burn wound assessment or documentation?')
    .setChoiceValues(freq)
    .setRequired(true);

  var photoFreq = ['Never', 'Rarely', 'Sometimes', 'Often', 'Always'];
  form.addMultipleChoiceItem()
    .setTitle('Do you use smartphone or camera photos for burn documentation?')
    .setChoiceValues(photoFreq)
    .setRequired(true);

  // Section B
  form.addPageBreakItem()
    .setTitle('Section B — Current pain points')
    .setHelpText('1 = Strongly disagree … 5 = Strongly agree.');

  var pain = [
    'Visual burn depth assessment is inconsistent between practitioners.',
    'It is difficult to compare the same wound across multiple visits using photos alone.',
    'Estimating burned area from photos is unreliable without marking the region.',
    'Written notes do not always match what is visible in the image.',
  ];
  pain.forEach(function (text) {
    addLikert(form, text);
  });

  // Section C
  form.addPageBreakItem()
    .setTitle('Section C — Desired system capabilities')
    .setHelpText('1 = Strongly disagree … 5 = Strongly agree.');

  var cap = [
    'The system should estimate burn degree (e.g., 1st / 2nd / 3rd) from an image.',
    'The system should show where the burn is on the image (outline/mask).',
    'The system should combine degree and approximate burned area into a severity score.',
    'The system should compare two photos of the same wound taken on different dates.',
    'The system should produce a structured report that staff can edit before saving.',
    'The system should work with ordinary photos (not only special cameras).',
  ];
  cap.forEach(function (text) {
    addLikert(form, text);
  });

  // Section D
  form.addPageBreakItem()
    .setTitle('Section D — Trust, safety, and non-functionals')
    .setHelpText('1 = Strongly disagree … 5 = Strongly agree.');

  var trust = [
    'A clear disclaimer ("research prototype, not a diagnosis") is essential.',
    'A human clinician must always make the final decision.',
    'The system must not suggest treatments or medications.',
    'I would trust results more if the system shows how severity was calculated.',
    'Waiting 1–2 minutes for results on a demo server is acceptable.',
    'Patient images must be stored securely and only for approved research use.',
  ];
  trust.forEach(function (text) {
    addLikert(form, text);
  });

  // Section E
  form.addPageBreakItem().setTitle('Section E — Open ended');

  form.addParagraphTextItem()
    .setTitle('One feature this prototype must include:')
    .setRequired(true);
  form.addParagraphTextItem()
    .setTitle('One thing the system must never do:')
    .setRequired(true);
  form.addParagraphTextItem().setTitle('Additional comments (optional):').setRequired(false);

  var editUrl = form.getEditUrl();
  var pubUrl = form.getPublishedUrl();
  Logger.log('Edit: ' + editUrl);
  Logger.log('Responder: ' + pubUrl);
}

function addLikert(form, questionText) {
  form.addScaleItem()
    .setTitle(questionText)
    .setBounds(1, 5)
    .setLabels('Strongly disagree', 'Strongly agree')
    .setRequired(true);
}