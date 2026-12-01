export const messages = {
  en: {
    overview: 'Overview', recommender: 'Customer recommender', evaluation: 'Model evaluation', sql: 'SQL analytics', experiment: 'A/B simulation', ai: 'AI analyst',
    workspace: 'WORKSPACE', navigation: 'NAVIGATION', synthetic: 'Synthetic dataset', syntheticNotice: 'Educational demo. All customer records, responses and eligibility rules are fictional — not real bank data.',
    welcome: 'Welcome to your intelligence studio', welcomeSub: 'Smarter recommendations. Clearer decisions.',
    overviewTitle: 'The intelligence behind every next move.', overviewIntro: 'From synthetic banking activity to relevant product recommendations — explore the complete machine learning workflow.',
    explore: 'Explore recommender', exploreModel: 'View model insights', heroEyebrow: 'PERSONALIZATION ENGINE · 2026',
    customers: 'Customers', products: 'Products', training: 'Training offers', holdout: 'Held-out offers', accepted: 'Accepted offers', trainCutoff: 'Training cutoff',
    trendTitle: 'Offer activity over time', trendSubtitle: 'Exposure volume and historical responses',
    acceptanceTitle: 'Product response rates', acceptanceSubtitle: 'Observed outcomes in the synthetic dataset',
    segmentTitle: 'Audience pulse', segmentSubtitle: 'Response rate by customer segment',
    workflow: 'How the engine works', step1: 'Generate data', step2: 'Train the model', step3: 'Rank eligible offers', step4: 'Evaluate & learn',
    recommenderTitle: 'Next best offer', recommenderSubtitle: 'Discover the right synthetic product for each individual customer.',
    selectCustomer: 'Choose customer', findCustomer: 'Search customer ID or segment…', segment: 'Segment', income: 'Monthly income', visits: 'App visits / 30d', savings: 'Monthly savings', risk: 'Risk band',
    recommendations: 'Recommendations', ranking: 'Ranking objective', byResponse: 'Predicted response', byValue: 'Illustrative value index', showing: 'Showing', of: 'of', eligible: 'eligible products',
    topK: 'Number of offers', noProducts: 'No demo-eligible unseen products remain.', exportCSV: 'Export recommendations', modelContext: 'Context, not a model attribution',
    valueHint: 'Value index = predicted probability × fictional unitless margin. This is not measured revenue or causal impact.',
    modelTitle: 'Model diagnostics', modelSubtitle: 'Offline quality, baseline comparison and segment-level prediction checks.',
    model: 'ML model', baseline: 'Popularity baseline', auc: 'ROC-AUC', ap: 'Average precision', ndcg: 'NDCG@3', hit: 'HitRate@3', brier: 'Brier score',
    comparisonTitle: 'Model vs baseline', higherBetter: 'Higher is better except Brier', calibrationTitle: 'Predicted vs observed', observed: 'Observed', predicted: 'Predicted',
    coefficients: 'Top model coefficients', coefNote: 'Coefficients are statistical associations, not customer-specific explanations or causal drivers.',
    evaluationCaveat: 'Top-K metrics evaluate logged held-out offers only. Offline ranking quality is not proof of real-world lift.',
    sqlTitle: 'SQL playground', sqlSubtitle: 'Read-only queries against the genuine demo SQLite database.', example: 'Example query', query: 'SQL query', runQuery: 'Run query', queryResults: 'Query results', noResults: 'Run a query to see results here.', readOnly: 'Read-only · SELECT / WITH · max 200 rows', rows: 'rows', truncated: 'Showing the first 200 rows',
    query1: 'Acceptance by segment', query2: 'Products by acceptance', query3: 'Training vs holdout', query4: 'High activity segments',
    experimentTitle: 'Experiment simulator', experimentSubtitle: 'Test a hypothetical uplift with randomized simulated groups.',
    experimentWarning: 'This is an independent simulation. It does not test the actual trained recommender or establish real business impact.',
    sampleSize: 'Customers per group', baseRate: 'Control response', effect: 'Assumed relative effect', seed: 'Random seed', runSimulation: 'Run simulation',
    control: 'Control', treatment: 'Treatment', difference: 'Difference', pValue: 'Two-sided p-value', confidence: '95% confidence interval', percentagePoints: 'percentage points',
    aiTitle: 'AI analyst workspace', aiSubtitle: 'Construct a bounded analytics prompt using validated aggregate evidence.',
    chooseTask: 'Choose an analysis task', taskCompare: 'Explain model vs baseline', taskTest: 'Design A/B test', taskSegments: 'Investigate segment differences', taskAgent: 'Design data quality agent',
    buildPrompt: 'Generate prompt', copyPrompt: 'Copy prompt', copySuccess: 'Copied!', downloadPrompt: 'Download .txt', safeAI: 'No personal information is sent to an AI service. This tool only prepares text.',
    footer: 'Built for learning · No real financial decisions', back: 'Back to overview', refresh: 'Refresh data', loading: 'Connecting to recommendation engine…',
    backendError: 'Could not reach the Python API. Start the API on port 8000 and reload the page.',
    allSynthetic: '100% SYNTHETIC', liveModel: 'Connected to trained model', about: 'About the dataset',
    low: 'Low', medium: 'Medium', high: 'High', statusReady: 'READY', active: 'ACTIVE', mlOperational: 'ML pipeline operational',
    lang: 'Language', appearance: 'Appearance', themeDark: 'Dark mode', themeLight: 'Light mode', response: 'Response rate',
    insight: 'DATA INSIGHT', cards: 'Cards', digital: 'Digital', lending: 'Lending', services: 'Services', savingsCat: 'Savings',
  },
  ka: {
    overview: 'მიმოხილვა', recommender: 'რეკომენდაციები', evaluation: 'მოდელის შეფასება', sql: 'SQL ანალიტიკა', experiment: 'A/B სიმულაცია', ai: 'AI ანალიტიკოსი',
    workspace: 'სამუშაო სივრცე', navigation: 'ნავიგაცია', synthetic: 'სინთეზური მონაცემები', syntheticNotice: 'სასწავლო დემო. ყველა მომხმარებელი, პასუხი და პროდუქტის ხელმისაწვდომობის წესი გამოგონილია — ეს არ არის რეალური საბანკო მონაცემები.',
    welcome: 'მოგესალმები ანალიტიკის სტუდიაში', welcomeSub: 'უკეთესი რეკომენდაციები. უფრო ნათელი გადაწყვეტილებები.',
    overviewTitle: 'ინტელექტი თითოეული სწორი შეთავაზების უკან.', overviewIntro: 'სინთეზური საბანკო აქტივობიდან პერსონალიზებულ შეთავაზებამდე — შეისწავლე მანქანური სწავლების მთელი პროცესი.',
    explore: 'რეკომენდაციების ნახვა', exploreModel: 'მოდელის ანალიზი', heroEyebrow: 'პერსონალიზაციის სისტემა · 2026',
    customers: 'მომხმარებლები', products: 'პროდუქტები', training: 'სასწავლო შეთავაზებები', holdout: 'სატესტო შეთავაზებები', accepted: 'მიღებული შეთავაზებები', trainCutoff: 'სწავლების ბოლო თარიღი',
    trendTitle: 'შეთავაზებების დინამიკა', trendSubtitle: 'შეთავაზებების რაოდენობა და მიღებული პასუხები',
    acceptanceTitle: 'პროდუქტების მიღების მაჩვენებელი', acceptanceSubtitle: 'ისტორიული პასუხები სინთეზურ მონაცემებში',
    segmentTitle: 'სეგმენტების შედარება', segmentSubtitle: 'მიღების მაჩვენებელი მომხმარებლის ტიპის მიხედვით',
    workflow: 'როგორ მუშაობს სისტემა', step1: 'მონაცემების გენერაცია', step2: 'მოდელის სწავლება', step3: 'შეთავაზებების დალაგება', step4: 'შეფასება და განვითარება',
    recommenderTitle: 'საუკეთესო შემდეგი შეთავაზება', recommenderSubtitle: 'აღმოაჩინე შესაბამისი პროდუქტი თითოეული სინთეზური მომხმარებლისთვის.',
    selectCustomer: 'აირჩიე მომხმარებელი', findCustomer: 'მოძებნე ID-ით ან სეგმენტით…', segment: 'სეგმენტი', income: 'თვიური შემოსავალი', visits: 'აპლიკაციის ვიზიტები / 30 დღე', savings: 'თვიური დანაზოგი', risk: 'რისკის კატეგორია',
    recommendations: 'რეკომენდაციები', ranking: 'დალაგების მიზანი', byResponse: 'პასუხის პროგნოზი', byValue: 'პირობითი ღირებულების ინდექსი', showing: 'ნაჩვენებია', of: '/', eligible: 'ხელმისაწვდომი პროდუქტი',
    topK: 'რეკომენდაციების რაოდენობა', noProducts: 'ამ მომხმარებლისთვის სხვა ხელმისაწვდომი პროდუქტი არ დარჩა.', exportCSV: 'რეკომენდაციების ექსპორტი', modelContext: 'კონტექსტი და არა მოდელის ატრიბუცია',
    valueHint: 'ღირებულების ინდექსი = პროგნოზირებული ალბათობა × გამოგონილი, უგანზომილებო მარჟა. ეს არ არის რეალური შემოსავალი ან მიზეზობრივი ეფექტი.',
    modelTitle: 'მოდელის დიაგნოსტიკა', modelSubtitle: 'სატესტო ხარისხი, საბაზისო მეთოდთან შედარება და პროგნოზების შემოწმება სეგმენტებით.',
    model: 'ML მოდელი', baseline: 'საბაზისო მოდელი', auc: 'ROC-AUC', ap: 'საშუალო სიზუსტე (AP)', ndcg: 'NDCG@3', hit: 'HitRate@3', brier: 'Brier-ის ქულა',
    comparisonTitle: 'ML vs საბაზისო', higherBetter: 'Brier-ის გარდა უკეთესია მაღალი შედეგი', calibrationTitle: 'პროგნოზი და რეალობა', observed: 'დაფიქსირებული', predicted: 'პროგნოზი',
    coefficients: 'მოდელის მთავარი კოეფიციენტები', coefNote: 'კოეფიციენტები ასახავს სტატისტიკურ კავშირს და არა კონკრეტული მომხმარებლის გადაწყვეტილების მიზეზს.',
    evaluationCaveat: 'Top-K მეტრიკები ითვლება მხოლოდ სატესტო პერიოდში რეალურად შეთავაზებულ პროდუქტებზე. ეს არ ამტკიცებს ბიზნესსარგებელს.',
    sqlTitle: 'SQL სამუშაო გარემო', sqlSubtitle: 'მხოლოდ წაკითხვის SQL მოთხოვნები პროექტის რეალურ SQLite ბაზაზე.', example: 'მოთხოვნის მაგალითი', query: 'SQL მოთხოვნა', runQuery: 'მოთხოვნის შესრულება', queryResults: 'SQL შედეგები', noResults: 'შედეგის სანახავად გაუშვი მოთხოვნა.', readOnly: 'მხოლოდ SELECT / WITH · მაქს. 200 სტრიქონი', rows: 'სტრიქონი', truncated: 'ნაჩვენებია პირველი 200 სტრიქონი',
    query1: 'მიღება სეგმენტების მიხედვით', query2: 'მიღება პროდუქტების მიხედვით', query3: 'სწავლება და ტესტი', query4: 'აქტიური სეგმენტები',
    experimentTitle: 'ექსპერიმენტის სიმულატორი', experimentSubtitle: 'შეამოწმე სავარაუდო ეფექტი შემთხვევითად განაწილებულ ჯგუფებში.',
    experimentWarning: 'ეს დამოუკიდებელი სიმულაციაა. არ ამოწმებს გაწვრთნილ რეკომენდერს და არ ადასტურებს საბანკო ბიზნესშედეგს.',
    sampleSize: 'მომხმარებლები თითო ჯგუფში', baseRate: 'საკონტროლო ჯგუფის შედეგი', effect: 'სავარაუდო ფარდობითი ეფექტი', seed: 'შემთხვევითი გენერატორის საწყისი რიცხვი', runSimulation: 'სიმულაციის გაშვება',
    control: 'საკონტროლო', treatment: 'ექსპერიმენტული', difference: 'სხვაობა', pValue: 'ორმხრივი p-მნიშვნელობა', confidence: '95%-იანი ნდობის ინტერვალი', percentagePoints: 'პროცენტული პუნქტი',
    aiTitle: 'AI ანალიტიკური სივრცე', aiSubtitle: 'შექმენი კონტექსტითა და რეალური აგრეგირებული შედეგებით გამყარებული პრომპტი.',
    chooseTask: 'აირჩიე ანალიტიკური ამოცანა', taskCompare: 'ML და საბაზისო მოდელის შედარება', taskTest: 'A/B ტესტის დაგეგმვა', taskSegments: 'სეგმენტების განსხვავებების კვლევა', taskAgent: 'მონაცემთა ხარისხის აგენტი',
    buildPrompt: 'პრომპტის შექმნა', copyPrompt: 'პრომპტის კოპირება', copySuccess: 'დაკოპირდა!', downloadPrompt: 'TXT ფაილის შენახვა', safeAI: 'პირადი მონაცემები AI სერვისს არ ეგზავნება. აქ მხოლოდ ტექსტი მზადდება.',
    footer: 'სასწავლო პროექტი · არა რეალური ფინანსური გადაწყვეტილება', back: 'მიმოხილვაზე დაბრუნება', refresh: 'განახლება', loading: 'მიმდინარეობს მოდელთან დაკავშირება…',
    backendError: 'Python API-სთან დაკავშირება ვერ მოხერხდა. გაუშვი API 8000 პორტზე და განაახლე გვერდი.',
    allSynthetic: '100% სინთეზური', liveModel: 'მოდელთან კავშირი აქტიურია', about: 'მონაცემების შესახებ',
    low: 'დაბალი', medium: 'საშუალო', high: 'მაღალი', statusReady: 'მზადაა', active: 'აქტიური', mlOperational: 'ML მოდელი აქტიურია',
    lang: 'ენა', appearance: 'გარეგნობა', themeDark: 'მუქი რეჟიმი', themeLight: 'ღია რეჟიმი', response: 'მიღების მაჩვენებელი',
    insight: 'მონაცემთა მიგნება', cards: 'ბარათები', digital: 'ციფრული', lending: 'სესხები', services: 'სერვისები', savingsCat: 'დანაზოგები',
  }
}

export const productLabels = {
  savings_plan: ['Smart Savings Plan', 'ჭკვიანი დანაზოგის გეგმა', 'Automated monthly saving goal', 'ყოველთვიური დანაზოგის ავტომატური მიზანი'],
  round_up: ['Round-up Savings', 'ხურდის დაგროვება', 'Save spare change from purchases', 'შენაძენებიდან ხურდის დანაზოგად ქცევა'],
  term_deposit: ['Term Deposit', 'ვადიანი ანაბარი', 'A fixed-term savings option', 'ფიქსირებული ვადით თანხის დაგროვება'],
  cashback_card: ['Everyday Cashback Card', 'ყოველდღიური ქეშბექ ბარათი', 'Reward eligible everyday purchases', 'ყოველდღიური შენაძენების ქეშბექი'],
  travel_card: ['Travel Benefits Card', 'სამოგზაურო ბარათი', 'Travel-oriented card rewards', 'სამოგზაურო ხარჯებზე შეღავათები'],
  bill_autopay: ['Bill AutoPay', 'გადახდების ავტომატიზაცია', 'Simplify recurring bill payments', 'რეგულარული გადასახადების ავტომატური გადახდა'],
  budget_coach: ['Budget Insights', 'ბიუჯეტის ანალიზი', 'Personal cash-flow and budget insights', 'შემოსავლებისა და ხარჯების პერსონალური ანალიზი'],
  premium_bundle: ['Premium Digital Bundle', 'პრემიუმ ციფრული პაკეტი', 'Enhanced features and support', 'დამატებითი ციფრული ფუნქციები და მხარდაჭერა'],
  installment: ['Installment Payments', 'განვადება', 'Split eligible purchases into installments', 'შენაძენების ეტაპობრივი გადახდა'],
  personal_loan: ['Personal Loan', 'სამომხმარებლო სესხი', 'A personal financing product', 'პირადი დაფინანსების პროდუქტი'],
  family_bundle: ['Family Banking Bundle', 'საოჯახო საბანკო პაკეტი', 'Shared household money-management tools', 'საოჯახო ფინანსების ერთობლივი მართვა'],
}

export const segmentsKa = { Student: 'სტუდენტი', 'Young Professional': 'ახალგაზრდა პროფესიონალი', Family: 'ოჯახი', Established: 'გამოცდილი მომხმარებელი', Retiree: 'პენსიონერი' }
export const categoriesKa = { Cards: 'ბარათები', Savings: 'დანაზოგები', Lending: 'სესხები', Digital: 'ციფრული', Services: 'სერვისები' }
export const contextualKa = {
  'Savings-oriented offer; monthly savings and customer segment are model inputs.': 'დანაზოგზე ორიენტირებული პროდუქტი; მოდელი იყენებს თვიურ დანაზოგსა და სეგმენტს.',
  'Travel-oriented offer; travel activity is available to the model.': 'სამოგზაურო შეთავაზება; მოდელს ხელმისაწვდომი აქვს მოგზაურობასთან დაკავშირებული აქტივობა.',
  'Shopping-oriented offer; e-commerce activity is available to the model.': 'შენაძენებზე ორიენტირებული პროდუქტი; მოდელი იყენებს ონლაინვაჭრობის აქტივობას.',
  'Digital-service offer; app activity is available to the model.': 'ციფრული სერვისი; მოდელი იყენებს აპლიკაციაში აქტივობას.',
  'Candidate is eligible under demo rules; score estimates response based on historical patterns.': 'პროდუქტი ხელმისაწვდომია დემო წესებით; ქულა აფასებს მოსალოდნელ პასუხს ისტორიული მონაცემებით.'
}

export function localizedProduct(id, fallback, lang, description=false) {
  const entry = productLabels[id];
  return entry ? entry[(description ? 2 : 0) + (lang === 'ka' ? 1 : 0)] : fallback;
}
export function localizedSegment(segment, lang) { return lang === 'ka' ? segmentsKa[segment] || segment : segment }
export function localizedCategory(category, lang) { return lang === 'ka' ? categoriesKa[category] || category : category }
export function localizedContext(context, lang) { return lang === 'ka' ? contextualKa[context] || context : context }
