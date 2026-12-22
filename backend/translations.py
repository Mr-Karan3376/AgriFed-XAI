from typing import Any

SUPPORTED_LANGUAGES = ("en", "te", "hi")

CROP_NAMES = {
    "rice": {"en": "Rice", "te": "వరి (బియ్యం)", "hi": "धान (चावल)"},
    "maize": {"en": "Maize", "te": "మొక్కజొన్న", "hi": "मक्का"},
    "chickpea": {"en": "Chickpea", "te": "శనగలు", "hi": "चना"},
    "kidneybeans": {"en": "Kidney Beans", "te": "రాజ్మా", "hi": "राजमा"},
    "pigeonpeas": {"en": "Pigeon Peas", "te": "కందులు", "hi": "अरहर (तूर दाल)"},
    "mothbeans": {"en": "Moth Beans", "te": "మొత్ పప్పు", "hi": "मोठ बीन्स"},
    "mungbean": {"en": "Mung Bean", "te": "పెసలు", "hi": "मूंग"},
    "blackgram": {"en": "Black Gram", "te": "మినుములు", "hi": "उड़द"},
    "lentil": {"en": "Lentil", "te": "ఎర్ర కందిపప్పు (మసూర్)", "hi": "मसूर"},
    "pomegranate": {"en": "Pomegranate", "te": "దానిమ్మ", "hi": "अनार"},
    "banana": {"en": "Banana", "te": "అరటి", "hi": "केला"},
    "mango": {"en": "Mango", "te": "మామిడి", "hi": "आम"},
    "grapes": {"en": "Grapes", "te": "ద్రాక్ష", "hi": "अंगूर"},
    "watermelon": {"en": "Watermelon", "te": "పుచ్చకాయ", "hi": "तरबूज"},
    "muskmelon": {"en": "Muskmelon", "te": "కర్బూజా", "hi": "खरबूजा"},
    "apple": {"en": "Apple", "te": "ఆపిల్", "hi": "सेब"},
    "orange": {"en": "Orange", "te": "నారింజ", "hi": "संतरा"},
    "papaya": {"en": "Papaya", "te": "బొప్పాయి", "hi": "पपीता"},
    "coconut": {"en": "Coconut", "te": "కొబ్బరి", "hi": "नारियल"},
    "cotton": {"en": "Cotton", "te": "పత్తి", "hi": "कपास"},
    "jute": {"en": "Jute", "te": "జనపనార", "hi": "जूट"},
    "coffee": {"en": "Coffee", "te": "కాఫీ", "hi": "कॉफी"},
}

NODE_NAMES = {
    "node_1": {"en": "Karimnagar Agri-Hub", "te": "కరీంనగర్ అగ్రి-హబ్", "hi": "करीमनगर एग्री-हब"},
    "node_2": {"en": "Warangal Agri-Hub", "te": "వరంగల్ అగ్రి-హబ్", "hi": "वारंगल एग्री-हब"},
    "node_3": {"en": "Nizamabad Agri-Hub", "te": "నిజామాబాద్ అగ్రి-హబ్", "hi": "निज़ामाबाद एग्री-हब"},
    "node_4": {"en": "Khammam Agri-Hub", "te": "ఖమ్మం అగ్రి-హబ్", "hi": "खम्मम एग्री-हब"},
    "node_5": {"en": "Nalgonda Agri-Hub", "te": "నల్గొండ అగ్రి-హబ్", "hi": "नलगोंडा एग्री-हब"},
}

FEATURE_LABELS = {
    "N": {"en": "Nitrogen (N)", "te": "నత్రజని (N)", "hi": "नाइट्रोजन (N)"},
    "P": {"en": "Phosphorus (P)", "te": "భాస్వరం (P)", "hi": "फास्फोरस (P)"},
    "K": {"en": "Potassium (K)", "te": "పొటాషియం (K)", "hi": "पोटैशियम (K)"},
    "temperature": {"en": "Temperature", "te": "ఉష్ణోగ్రత", "hi": "तापमान"},
    "humidity": {"en": "Humidity", "te": "తేమ శాతం", "hi": "नमी (आर्द्रता)"},
    "ph": {"en": "Soil pH", "te": "నేల pH స్థాయి", "hi": "मिट्टी का pH"},
    "rainfall": {"en": "Rainfall", "te": "వర్షపాతం", "hi": "वर्षा (बारिश)"},
}

STATUS_LABELS = {
    "optimal": {"en": "Optimal", "te": "అనుకూలం", "hi": "उपयुक्त"},
    "acceptable": {"en": "Acceptable", "te": "సరిపోతుంది", "hi": "स्वीकार्य"},
    "low": {"en": "Low", "te": "తక్కువ", "hi": "कम"},
    "high": {"en": "High", "te": "ఎక్కువ", "hi": "अधिक"},
}

UI_STRINGS = {
    "en": {
        "app_title": "AgriFed XAI",
        "app_subtitle": "Privacy-First Federated Crop Recommendation with Explainable AI",
        "nav_recommend": "Crop Advisor",
        "nav_dashboard": "FL Privacy Dashboard",
        "privacy_badge": "Trained via Federated Learning — Raw farmer data stays local",
        "banner_metrics_fmt": "FedAvg Global Accuracy: {acc}% | {nodes} Regional Agri-Hubs",
        "form_heading": "Enter Soil & Weather Conditions",
        "region_label": "Regional Agri-Hub",
        "local_node_tag": "Local Node",
        "preset_label": "Quick Demo Presets:",
        "privacy_mode_label": "Strict Privacy Mode (do not save my raw soil values in central log)",
        "predict_btn": "Recommend Best Crop",
        "voice_input_btn": "Guided Voice Entry",
        "voice_guide_btn": "How to Use (Voice)",
        "voice_stop_btn": "Stop Voice",
        "listen_btn": "Listen to Advice",
        "stop_btn": "Stop Audio",
        "empty_title": "Ready to Analyze Your Field",
        "empty_desc": "Tap How to Use (Voice) for spoken instructions, pick a preset, use Guided Voice Entry, or click Recommend Best Crop.",
        "recommended_label": "Recommended Crop",
        "confidence_label": "Model Confidence",
        "why_heading": "Why This Crop? (Explainable AI)",
        "tips_heading": "Field Action Tips",
        "alternatives_heading": "Other Suitable Crops",
        "soil_fit_heading": "Parameter-by-Parameter Soil Fit",
        "th_param": "Parameter",
        "th_your_val": "Your Value",
        "th_ideal": "Ideal Band (25–75%)",
        "th_shap": "SHAP Impact",
        "th_status": "Status",
        "history_heading": "Recent Recommendations Log",
        "refresh_btn": "Refresh",
        "th_hub": "Regional Hub",
        "th_crop": "Recommended Crop",
        "th_conf": "Confidence",
        "th_climate": "Temp / Hum / pH / Rain",
        "th_lang": "Lang",
        "history_empty": "No recommendations yet.",
        "shap_legend": "SHAP Contribution (Green = Supports Crop, Red = Pushes Against)",
        "shap_xaxis": "SHAP Impact on Probability",
        "privacy_not_stored": "Strict Privacy Mode — Not saved centrally",
        "record_label": "Record",
        # Dashboard strings
        "dash_privacy": "Raw farmer soil & weather data stays local on regional nodes; only model weights are aggregated via FedAvg.",
        "dash_dp_label": "DP Noise (σ):",
        "dash_run_round": "Run Live FedAvg Round",
        "dash_running_round": "Training 5 Local Nodes & Aggregating...",
        "kpi_fl_acc": "Federated Accuracy",
        "kpi_cent_acc": "Centralized Baseline",
        "kpi_rounds": "FL Rounds Completed",
        "kpi_nodes": "Regional Agri-Hubs",
        "kpi_preds": "Predictions Served",
        "kpi_raw_zero": "0 Raw Rows Uploaded",
        "kpi_macro_f1": "Macro-F1",
        "kpi_test_loss": "Test Loss",
        "kpi_local_contribs": "Local Contributions",
        "chart_acc_title": "Global Accuracy Across FL Rounds",
        "chart_loss_title": "Global Loss Convergence",
        "chart_fl_acc_lbl": "Federated Global Model (%)",
        "chart_cent_acc_lbl": "Centralized Baseline (%)",
        "chart_fl_loss_lbl": "Federated Test Loss",
        "chart_cent_loss_lbl": "Centralized Loss",
        "nodes_card_title": "Regional Agri-Hub Private Nodes",
        "th_node_id": "Node ID",
        "th_local_samples": "Local Samples",
        "th_unique_crops": "Unique Crops",
        "th_data_privacy": "Data Privacy",
        "badge_private_only": "Private Local Only",
        "contrib_card_title": "Contribute Verified Sample (Local-Only Demo)",
        "contrib_desc": "Saves a farmer's verified harvest record strictly inside the chosen regional hub's private CSV (never uploaded to the central database). Then click Run Live FedAvg Round above to update the global AI model privately.",
        "contrib_node_lbl": "Regional Node",
        "contrib_crop_lbl": "Verified Crop",
        "contrib_submit_btn": "Save Privately to Local Hub",
        "audit_card_title": "Privacy Audit Log (Local-Only Contributions)",
        "th_timestamp": "Timestamp (UTC)",
        "th_crop_label": "Crop Label",
        "th_storage_policy": "Storage Policy",
        "badge_stored_local": "Stored Locally Only",
        "audit_empty": "No manual local contributions logged yet.",
        "speech_locale": "en-IN",
    },
    "te": {
        "app_title": "అగ్రిఫెడ్ XAI",
        "app_subtitle": "రైతుల డేటా గోప్యతతో కూడిన AI పంట సూచన వ్యవస్థ",
        "nav_recommend": "పంట సూచన",
        "nav_dashboard": "ఫెడరేటెడ్ డాష్‌బోర్డ్",
        "privacy_badge": "ఫెడరేటెడ్ లెర్నింగ్ — మీ నేల డేటా స్థానికంగానే సురక్షితంగా ఉంటుంది",
        "banner_metrics_fmt": "FedAvg ఖచ్చితత్వం: {acc}% | {nodes} ప్రాంతీయ అగ్రి-హబ్‌లు",
        "form_heading": "నేల మరియు వాతావరణ వివరాలను నమోదు చేయండి",
        "region_label": "ప్రాంతీయ అగ్రి-హబ్",
        "local_node_tag": "స్థానిక నోడ్",
        "preset_label": "త్వరిత నమూనాలు:",
        "privacy_mode_label": "పూర్తి గోప్యత మోడ్ (నా నేల విలువలను సెంట్రల్ లాగ్‌లో సేవ్ చేయవద్దు)",
        "predict_btn": "ఉత్తమ పంటను సూచించండి",
        "voice_input_btn": "వాయిస్ ద్వారా నమోదు",
        "voice_guide_btn": "ఎలా వాడాలి (వాయిస్)",
        "voice_stop_btn": "వాయిస్ ఆపండి",
        "listen_btn": "సూచనను వినండి",
        "stop_btn": "ఆపండి",
        "empty_title": "మీ పొలాన్ని విశ్లేషించడానికి సిద్ధంగా ఉంది",
        "empty_desc": "వాయిస్ మార్గదర్శి కోసం 'ఎలా వాడాలి' నొక్కండి, లేదా త్వరిత నమూనా ఎంచుకుని 'ఉత్తమ పంటను సూచించండి' నొక్కండి.",
        "recommended_label": "సూచించిన పంట",
        "confidence_label": "AI నమ్మకం",
        "why_heading": "ఈ పంట ఎందుకు అనుకూలం? (XAI వివరణ)",
        "tips_heading": "రైతుకు ముఖ్య సూచనలు",
        "alternatives_heading": "ఇతర అనుకూల పంటలు",
        "soil_fit_heading": "ప్రతి అంశం యొక్క నేల అనుకూలత",
        "th_param": "అంశం",
        "th_your_val": "మీ విలువ",
        "th_ideal": "ఆదర్శ స్థాయి (25–75%)",
        "th_shap": "SHAP ప్రభావం",
        "th_status": "స్థితి",
        "history_heading": "ఇటీవలి పంట సూచనల వివరాలు",
        "refresh_btn": "రిఫ్రెష్",
        "th_hub": "ప్రాంతీయ హబ్",
        "th_crop": "సూచించిన పంట",
        "th_conf": "నమ్మకం",
        "th_climate": "ఉష్ణోగ్రత / తేమ / pH / వర్షం",
        "th_lang": "భాష",
        "history_empty": "ఇంకా సూచనలు నమోదు కాలేదు.",
        "shap_legend": "SHAP ప్రభావం (ఆకుపచ్చ = అనుకూలం, ఎరుపు = ప్రతికూలం)",
        "shap_xaxis": "సంభావ్యతపై SHAP ప్రభావం",
        "privacy_not_stored": "పూర్తి గోప్యత మోడ్ — సెంట్రల్ డేటాబేస్‌లో సేవ్ కాలేదు",
        "record_label": "రికార్డ్",
        # Dashboard strings
        "dash_privacy": "రైతుల నేల మరియు వాతావరణ డేటా స్థానిక హబ్‌లలోనే ఉంటుంది; కేవలం మోడల్ బరువులు మాత్రమే FedAvg ద్వారా కలుపబడతాయి.",
        "dash_dp_label": "DP గోప్యత (σ):",
        "dash_run_round": "లైవ్ FedAvg రౌండ్ నడపండి",
        "dash_running_round": "5 స్థానిక హబ్‌లలో శిక్షణ జరుగుతోంది...",
        "kpi_fl_acc": "ఫెడరేటెడ్ ఖచ్చితత్వం",
        "kpi_cent_acc": "సెంట్రలైజ్డ్ బేస్‌లైన్",
        "kpi_rounds": "పూర్తయిన FL రౌండ్లు",
        "kpi_nodes": "ప్రాంతీయ అగ్రి-హబ్‌లు",
        "kpi_preds": "అందించిన సూచనలు",
        "kpi_raw_zero": "0 ముడి రికార్డులు అప్‌లోడ్ అయ్యాయి",
        "kpi_macro_f1": "మ్యాక్రో-F1",
        "kpi_test_loss": "టెస్ట్ లాస్",
        "kpi_local_contribs": "స్థానిక నమూనాలు",
        "chart_acc_title": "FL రౌండ్లలో గ్లోబల్ ఖచ్చితత్వం",
        "chart_loss_title": "గ్లోబల్ లాస్ తగ్గుదల",
        "chart_fl_acc_lbl": "ఫెడరేటెడ్ గ్లోబల్ మోడల్ (%)",
        "chart_cent_acc_lbl": "సెంట్రలైజ్డ్ బేస్‌లైన్ (%)",
        "chart_fl_loss_lbl": "ఫెడరేటెడ్ టెస్ట్ లాస్",
        "chart_cent_loss_lbl": "సెంట్రలైజ్డ్ లాస్",
        "nodes_card_title": "ప్రాంతీయ అగ్రి-హబ్ ప్రైవేట్ నోడ్స్",
        "th_node_id": "నోడ్ ఐడి",
        "th_local_samples": "స్థానిక నమూనాలు",
        "th_unique_crops": "పంట రకాలు",
        "th_data_privacy": "డేటా గోప్యత",
        "badge_private_only": "స్థానిక గోప్యత మాత్రమే",
        "contrib_card_title": "ధృవీకరించిన పంట నమూనాను చేర్చండి (స్థానికం)",
        "contrib_desc": "రైతు యొక్క పంట వివరాలను ఎంచుకున్న ప్రాంతీయ హబ్ CSV లో మాత్రమే సురక్షితంగా సేవ్ చేస్తుంది (సెంట్రల్ డేటాబేస్‌కు వెళ్ళదు). తర్వాత పైన ఉన్న లైవ్ FedAvg రౌండ్ నొక్కండి.",
        "contrib_node_lbl": "ప్రాంతీయ నోడ్",
        "contrib_crop_lbl": "ధృవీకరించిన పంట",
        "contrib_submit_btn": "స్థానిక హబ్‌లో గోప్యంగా సేవ్ చేయండి",
        "audit_card_title": "గోప్యత ఆడిట్ లాగ్ (స్థానిక నమూనాలు మాత్రమే)",
        "th_timestamp": "సమయం (UTC)",
        "th_crop_label": "పంట పేరు",
        "th_storage_policy": "నిల్వ విధానం",
        "badge_stored_local": "స్థానికంగా మాత్రమే నిల్వ",
        "audit_empty": "ఇంకా స్థానిక నమూనాలు చేర్చబడలేదు.",
        "speech_locale": "te-IN",
    },
    "hi": {
        "app_title": "एग्रीफेड XAI",
        "app_subtitle": "किसान डेटा गोपनीयता के साथ फेडरेटेड AI फसल सलाहकार",
        "nav_recommend": "फसल सलाह",
        "nav_dashboard": "फेडरेटेड डैशबोर्ड",
        "privacy_badge": "फेडरेटेड लर्निंग — आपका मिट्टी डेटा स्थानीय केंद्र पर सुरक्षित रहता है",
        "banner_metrics_fmt": "FedAvg ग्लोबल सटीकता: {acc}% | {nodes} क्षेत्रीय एग्री-हब",
        "form_heading": "मिट्टी और मौसम की जानकारी दर्ज करें",
        "region_label": "क्षेत्रीय एग्री-हब",
        "local_node_tag": "स्थानीय नोड",
        "preset_label": "त्वरित उदाहरण:",
        "privacy_mode_label": "पूर्ण गोपनीयता मोड (मेरा मिट्टी डेटा केंद्रीय लॉग में सहेजें नहीं)",
        "predict_btn": "सर्वोत्तम फसल की सिफारिश करें",
        "voice_input_btn": "बोलकर दर्ज करें",
        "voice_guide_btn": "उपयोग कैसे करें (आवाज़)",
        "voice_stop_btn": "आवाज़ रोकें",
        "listen_btn": "सलाह सुनें",
        "stop_btn": "रोकें",
        "empty_title": "आपके खेत का विश्लेषण करने के लिए तैयार",
        "empty_desc": "बोलकर मार्गदर्शन के लिए 'उपयोग कैसे करें' दबाएं, कोई उदाहरण चुनें, या 'सर्वोत्तम फसल की सिफारिश करें' दबाएं।",
        "recommended_label": "सुझाई गई फसल",
        "confidence_label": "AI विश्वास स्तर",
        "why_heading": "यह फसल क्यों उपयुक्त है? (XAI कारण)",
        "tips_heading": "खेत के लिए सुझाव",
        "alternatives_heading": "अन्य उपयुक्त फसलें",
        "soil_fit_heading": "प्रत्येक मानक के अनुसार मिट्टी की अनुकूलता",
        "th_param": "मानक",
        "th_your_val": "आपका मान",
        "th_ideal": "आदर्श सीमा (25–75%)",
        "th_shap": "SHAP प्रभाव",
        "th_status": "स्थिति",
        "history_heading": "हाल की फसल सिफारिशें",
        "refresh_btn": "रीफ्रेश",
        "th_hub": "क्षेत्रीय हब",
        "th_crop": "सुझाई गई फसल",
        "th_conf": "विश्वास",
        "th_climate": "तापमान / नमी / pH / वर्षा",
        "th_lang": "भाषा",
        "history_empty": "अभी तक कोई सिफारिश दर्ज नहीं हुई है।",
        "shap_legend": "SHAP योगदान (हरा = फसल के अनुकूल, लाल = प्रतिकूल)",
        "shap_xaxis": "संभावना पर SHAP प्रभाव",
        "privacy_not_stored": "पूर्ण गोपनीयता मोड — केंद्रीय डेटाबेस में नहीं सहेजा गया",
        "record_label": "रिकॉर्ड",
        # Dashboard strings
        "dash_privacy": "किसानों का मिट्टी और मौसम डेटा स्थानीय केंद्रों पर ही रहता है; केवल मॉडल वेट्स को FedAvg द्वारा जोड़ा जाता है।",
        "dash_dp_label": "DP गोपनीयता (σ):",
        "dash_run_round": "लाइव FedAvg राउंड चलाएं",
        "dash_running_round": "5 स्थानीय केंद्रों पर प्रशिक्षण जारी है...",
        "kpi_fl_acc": "फेडरेटेड सटीकता",
        "kpi_cent_acc": "सेंट्रलाइज्ड बेसलाइन",
        "kpi_rounds": "पूर्ण FL राउंड",
        "kpi_nodes": "क्षेत्रीय एग्री-हब",
        "kpi_preds": "कुल सिफारिशें",
        "kpi_raw_zero": "0 कच्चा डेटा अपलोड हुआ",
        "kpi_macro_f1": "मैक्रो-F1",
        "kpi_test_loss": "टेस्ट लॉस",
        "kpi_local_contribs": "स्थानीय योगदान",
        "chart_acc_title": "FL राउंड में ग्लोबल सटीकता",
        "chart_loss_title": "ग्लोबल लॉस सुधार",
        "chart_fl_acc_lbl": "फेडरेटेड ग्लोबल मॉडल (%)",
        "chart_cent_acc_lbl": "सेंट्रलाइज्ड बेसलाइन (%)",
        "chart_fl_loss_lbl": "फेडरेटेड टेस्ट लॉस",
        "chart_cent_loss_lbl": "सेंट्रलाइज्ड लॉस",
        "nodes_card_title": "क्षेत्रीय एग्री-हब प्राइवेट नोड्स",
        "th_node_id": "नोड आईडी",
        "th_local_samples": "स्थानीय नमूने",
        "th_unique_crops": "कुल फसलें",
        "th_data_privacy": "डेटा गोपनीयता",
        "badge_private_only": "केवल स्थानीय गोपनीय",
        "contrib_card_title": "सत्यापित नमूना जोड़ें (स्थानीय डेमो)",
        "contrib_desc": "किसान का फसल रिकॉर्ड केवल चुने गए क्षेत्रीय केंद्र की निजी CSV फाइल में सहेजता है (केंद्रीय सर्वर पर नहीं)। फिर ऊपर लाइव FedAvg राउंड चलाएं।",
        "contrib_node_lbl": "क्षेत्रीय नोड",
        "contrib_crop_lbl": "सत्यापित फसल",
        "contrib_submit_btn": "स्थानीय केंद्र में गोपनीय रूप से सहेजें",
        "audit_card_title": "गोपनीयता ऑडिट लॉग (केवल स्थानीय योगदान)",
        "th_timestamp": "समय (UTC)",
        "th_crop_label": "फसल का नाम",
        "th_storage_policy": "संग्रहण नीति",
        "badge_stored_local": "केवल स्थानीय रूप से सहेजा गया",
        "audit_empty": "अभी तक कोई स्थानीय योगदान दर्ज नहीं किया गया है।",
        "speech_locale": "hi-IN",
    },
}

VOICE_PROMPTS = {
    "en": {
        "guide": (
            "Welcome to AgriFed XAI. You can pick a quick demo preset, move the sliders, "
            "or tap Guided Voice Entry to answer seven short questions one by one. "
            "You can also tap the small microphone next to any single field to change just that number. "
            "Once ready, tap Recommend Best Crop to hear your crop suggestion and reasons."
        ),
        "wizard_intro": (
            "Starting guided voice entry. I will ask for seven soil and weather values one by one. "
            "Say one number after each question, or say skip to keep the current value, or stop to cancel."
        ),
        "questions": {
            "N": "Step 1 of 7. What is your soil Nitrogen value? Say a number between 0 and 140.",
            "P": "Step 2 of 7. What is your soil Phosphorus value? Say a number between 5 and 145.",
            "K": "Step 3 of 7. What is your soil Potassium value? Say a number between 5 and 205.",
            "temperature": "Step 4 of 7. What is the temperature in degrees Celsius?",
            "humidity": "Step 5 of 7. What is the humidity percentage?",
            "ph": "Step 6 of 7. What is your soil pH value? For example, 6 point 5.",
            "rainfall": "Step 7 of 7. What is the expected rainfall in millimeters?",
        },
        "confirmed": "{feature} set to {value}.",
        "skipped": "Keeping current {feature}.",
        "retry": "I did not catch a number. Please say a single number for {feature}, or say skip.",
        "cancelled": "Voice entry stopped.",
        "completing": "All values recorded. Analyzing your field now.",
        "single_prompt": "Please say the value for {feature}.",
    },
    "te": {
        "guide": (
            "అగ్రిఫెడ్ XAI కి స్వాగతం. మీరు త్వరిత నమూనాను ఎంచుకోవచ్చు, స్లైడర్లను మార్చవచ్చు, "
            "లేదా వాయిస్ ద్వారా నమోదు బటన్ నొక్కి ఏడు విలువలను ఒక్కొక్కటిగా చెప్పవచ్చు. "
            "ఏదైనా ఒక్క విలువను మార్చాలంటే దాని పక్కన ఉన్న మైక్ బటన్ నొక్కండి. "
            "తర్వాత ఉత్తమ పంటను సూచించండి నొక్కిన వెంటనే ఫలితం వినిపిస్తుంది."
        ),
        "wizard_intro": (
            "వాయిస్ నమోదు ప్రారంభమైంది. నేను ఏడు నేల మరియు వాతావరణ ప్రశ్నలు ఒక్కొక్కటిగా అడుగుతాను. "
            "ప్రతి ప్రశ్న తర్వాత ఒక సంఖ్య చెప్పండి. మార్చకూడదనుకుంటే స్కిప్ అని చెప్పండి."
        ),
        "questions": {
            "N": "మొదటి ప్రశ్న. నత్రజని విలువ ఎంత? సున్నా నుండి నూట నలభై మధ్య సంఖ్య చెప్పండి.",
            "P": "రెండవ ప్రశ్న. భాస్వరం విలువ ఎంత?",
            "K": "మూడవ ప్రశ్న. పొటాషియం విలువ ఎంత?",
            "temperature": "నాలుగవ ప్రశ్న. ఉష్ణోగ్రత ఎన్ని డిగ్రీలు?",
            "humidity": "ఐదవ ప్రశ్న. వాతావరణ తేమ శాతం ఎంత?",
            "ph": "ఆరవ ప్రశ్న. నేల పి హెచ్ విలువ ఎంత? ఉదాహరణకు ఆరు పాయింట్ ఐదు.",
            "rainfall": "ఏడవ ప్రశ్న. వర్షపాతం ఎన్ని మిల్లీమీటర్లు?",
        },
        "confirmed": "{feature} {value} గా నమోదైంది.",
        "skipped": "{feature} ప్రస్తుత విలువనే ఉంచాము.",
        "retry": "సంఖ్య సరిగా వినిపించలేదు. దయచేసి {feature} కోసం ఒక సంఖ్య చెప్పండి లేదా స్కిప్ అనండి.",
        "cancelled": "వాయిస్ నమోదు ఆపివేయబడింది.",
        "completing": "అన్ని విలువలు నమోదయ్యాయి. మీ పొలానికి ఉత్తమ పంటను విశ్లేషిస్తున్నాము.",
        "single_prompt": "దయచేసి {feature} విలువ చెప్పండి.",
    },
    "hi": {
        "guide": (
            "एग्रीफेड XAI में आपका स्वागत है। आप त्वरित उदाहरण चुन सकते हैं, स्लाइडर बदल सकते हैं, "
            "या बोलकर दर्ज करें बटन दबाकर सात मान एक-एक करके बता सकते हैं। "
            "किसी एक मान को बदलने के लिए उसके पास वाला माइक बटन दबाएं। "
            "फिर सर्वोत्तम फसल की सिफारिश करें दबाएं और सलाह सुनें।"
        ),
        "wizard_intro": (
            "वॉइस इनपुट शुरू हो रहा है। मैं मिट्टी और मौसम के सात सवाल एक-एक करके पूछूंगा। "
            "हर सवाल के बाद सिर्फ एक संख्या बोलें, या छोड़ने के लिए स्किप कहें।"
        ),
        "questions": {
            "N": "पहला सवाल। मिट्टी में नाइट्रोजन का मान कितना है?",
            "P": "दूसरा सवाल। फास्फोरस का मान कितना है?",
            "K": "तीसरा सवाल। पोटैशियम का मान कितना है?",
            "temperature": "चौथा सवाल। तापमान कितने डिग्री सेल्सियस है?",
            "humidity": "पांचवां सवाल। हवा में नमी कितने प्रतिशत है?",
            "ph": "छठा सवाल। मिट्टी का पी एच मान कितना है? जैसे 6 पॉइंट 5।",
            "rainfall": "सातवां सवाल। वर्षा कितने मिलीमीटर है?",
        },
        "confirmed": "{feature} {value} दर्ज किया गया।",
        "skipped": "{feature} का पुराना मान रखा गया।",
        "retry": "संख्या समझ नहीं आई। कृपया {feature} के लिए एक संख्या बोलें या स्किप कहें।",
        "cancelled": "वॉइस इनपुट रोक दिया गया है।",
        "completing": "सभी मान दर्ज हो गए हैं। अब आपकी फसल का विश्लेषण किया जा रहा है।",
        "single_prompt": "कृपया {feature} का मान बोलें।",
    },
}

SAMPLE_PRESETS = [
    {
        "id": "paddy",
        "name": {"en": "Karimnagar Paddy", "te": "కరీంనగర్ వరి", "hi": "करीमनगर धान"},
        "values": {"N": 90, "P": 42, "K": 43, "temperature": 23.0, "humidity": 82.0, "ph": 6.5, "rainfall": 220.0},
    },
    {
        "id": "cotton",
        "name": {"en": "Warangal Cotton", "te": "వరంగల్ పత్తి", "hi": "वारंगल कपास"},
        "values": {"N": 120, "P": 46, "K": 20, "temperature": 24.5, "humidity": 80.0, "ph": 7.0, "rainfall": 82.0},
    },
    {
        "id": "chickpea",
        "name": {"en": "Dryland Chickpea", "te": "మెట్ట శనగలు", "hi": "शुष्क भूमि चना"},
        "values": {"N": 40, "P": 70, "K": 80, "temperature": 18.5, "humidity": 17.0, "ph": 7.2, "rainfall": 80.0},
    },
    {
        "id": "maize",
        "name": {"en": "Kharif Maize", "te": "ఖరీఫ్ మొక్కజొన్న", "hi": "खरीफ मक्का"},
        "values": {"N": 80, "P": 48, "K": 20, "temperature": 23.0, "humidity": 65.0, "ph": 6.2, "rainfall": 85.0},
    },
    {
        "id": "banana",
        "name": {"en": "Banana Orchard", "te": "అరటి తోట", "hi": "केले का बाग"},
        "values": {"N": 100, "P": 82, "K": 50, "temperature": 27.5, "humidity": 80.0, "ph": 6.0, "rainfall": 105.0},
    },
]


def normalize_lang(lang: str | None) -> str:
    if not lang:
        return "en"
    code = lang.strip().lower()[:2]
    return code if code in SUPPORTED_LANGUAGES else "en"


def get_crop_name(crop_key: str, lang: str) -> str:
    return CROP_NAMES.get(crop_key, {}).get(lang, crop_key.title())


def get_node_name(client_id: str, lang: str) -> str:
    return NODE_NAMES.get(client_id, {}).get(lang, client_id)


def _localized_reason(contrib: dict, crop_display: str, lang: str) -> str:
    feat_name = FEATURE_LABELS[contrib["feature"]][lang]
    val = contrib["value"]
    unit = contrib["unit"]
    ir = contrib["ideal_range"]
    pct = contrib["impact_pct"]

    if lang == "te":
        return (
            f"{feat_name} ({val} {unit}) {crop_display} పంటకు బాగా అనుకూలంగా ఉంది "
            f"(ఆదర్శ స్థాయి: {ir['p25']}–{ir['p75']} {unit}, ప్రభావం +{pct}%)."
        )
    if lang == "hi":
        return (
            f"{feat_name} ({val} {unit}) {crop_display} की खेती के लिए बहुत उपयुक्त है "
            f"(आदर्श स्तर: {ir['p25']}–{ir['p75']} {unit}, प्रभाव +{pct}%)."
        )
    return (
        f"{feat_name} ({val} {unit}) strongly supports {crop_display} "
        f"(ideal band: {ir['p25']}–{ir['p75']} {unit}, +{pct}% influence)."
    )


def _localized_tip(tip_item: dict, crop_display: str, contrib_map: dict, lang: str) -> str:
    feat = tip_item["feature"]
    status = tip_item["status"]

    if feat == "all":
        if lang == "te":
            return f"మీ నేల మరియు వాతావరణ విలువలన్నీ {crop_display} సాగుకు ఆరోగ్యకరమైన పరిధిలో ఉన్నాయి."
        if lang == "hi":
            return f"आपकी मिट्टी और मौसम के सभी मान {crop_display} की खेती के लिए आदर्श सीमा में हैं।"
        return tip_item["tip"]

    c = contrib_map[feat]
    feat_name = FEATURE_LABELS[feat][lang]
    ir = c["ideal_range"]
    target = f"{ir['p25']}–{ir['p75']} {c['unit']}"

    if lang == "te":
        if status == "low":
            return f"{feat_name} ({c['value']} {c['unit']}) తక్కువగా ఉంది (ఆదర్శం: {target}). తగిన పోషకాలు లేదా నీటి యాజమాన్యం పాటించండి."
        return f"{feat_name} ({c['value']} {c['unit']}) ఎక్కువగా ఉంది (ఆదర్శం: {target}). అదనపు ఎరువులు తగ్గించి, డ్రైనేజీని పరిశీలించండి."

    if lang == "hi":
        if status == "low":
            return f"{feat_name} ({c['value']} {c['unit']}) कम है (आदर्श: {target})। उचित खाद या सिंचाई की व्यवस्था करें।"
        return f"{feat_name} ({c['value']} {c['unit']}) अधिक है (आदर्श: {target})। अतिरिक्त उर्वरक कम करें और जल निकासी बनाए रखें।"

    return tip_item["tip"]


def _localized_ood_message(ood_features: list[str], lang: str) -> str:
    names = ", ".join(FEATURE_LABELS[f][lang] for f in ood_features if f in FEATURE_LABELS)
    if lang == "te":
        return (
            f"హెచ్చరిక: మీరు నమోదు చేసిన నేల/వాతావరణ విలువలు ({names or 'అనేక అంశాలు'}) సాధారణ వ్యవసాయ పరిధికి వెలుపల ఉన్నాయి. "
            "దయచేసి విలువలను మళ్లీ తనిఖీ చేయండి మరియు పంట వేసే ముందు స్థానిక వ్యవసాయ అధికారిని సంప్రదించండి."
        )
    if lang == "hi":
        return (
            f"चेतावनी: दर्ज किए गए मिट्टी/मौसम के मान ({names or 'कई मानक'}) सामान्य कृषि सीमा से बाहर हैं। "
            "कृपया मान दोबारा जांचें और बुवाई से पहले स्थानीय कृषि विशेषज्ञ से सलाह लें।"
        )
    return (
        f"Warning: Extreme soil/climate readings detected outside normal agronomic bounds ({names or 'multiple parameters'}). "
        "Treat this AI match as low-reliability, double-check your sensor/lab values, and consult a local agronomist before sowing."
    )


def _localized_ambiguity_message(top_preds: list[dict], lang: str) -> str:
    first = top_preds[0]
    second = top_preds[1]
    if lang == "te":
        return (
            f"గమనిక: మీ నేల పరిస్థితులు {first['crop_name']} ({first['confidence']}%) మరియు "
            f"{second['crop_name']} ({second['confidence']}%) రెండింటికీ దగ్గరగా ఉన్నాయి. నీటి లభ్యత మరియు మార్కెట్ ధర ఆధారంగా ఎంచుకోండి."
        )
    if lang == "hi":
        return (
            f"ध्यान दें: आपकी मिट्टी की स्थिति {first['crop_name']} ({first['confidence']}%) और "
            f"{second['crop_name']} ({second['confidence']}%) दोनों के करीब है। सिंचाई और बाजार मूल्य के आधार पर चयन करें।"
        )
    return (
        f"Close Match Notice: Conditions sit near the boundary between {first['crop_name']} ({first['confidence']}%) "
        f"and {second['crop_name']} ({second['confidence']}%). Consider local water availability and market price."
    )


def localize_prediction(result: dict[str, Any], lang: str) -> dict[str, Any]:
    lang = normalize_lang(lang)
    crop_key = result["recommended_crop"]
    crop_display = get_crop_name(crop_key, lang)

    localized_top = [
        {
            "crop_key": p["crop"],
            "crop_name": get_crop_name(p["crop"], lang),
            "confidence": p["confidence"],
        }
        for p in result["top_predictions"]
    ]

    contrib_map = {}
    localized_contribs = []
    for c in result["feature_contributions"]:
        item = dict(c)
        item["localized_label"] = FEATURE_LABELS[c["feature"]][lang]
        item["localized_status"] = STATUS_LABELS[c["range_status"]][lang]
        localized_contribs.append(item)
        contrib_map[c["feature"]] = item

    positives = [c for c in localized_contribs if c["direction"] == "positive"][:3]
    localized_reasons = [_localized_reason(c, crop_display, lang) for c in positives]

    localized_tips = [
        {
            "feature": t["feature"],
            "status": t["status"],
            "tip": _localized_tip(t, crop_display, contrib_map, lang),
        }
        for t in result["actionable_tips"]
    ]

    ood_message = _localized_ood_message(result.get("ood_features", []), lang) if result.get("ood_warning") else None
    ambiguity_message = _localized_ambiguity_message(localized_top, lang) if result.get("ambiguity_warning") else None

    top_reason = localized_reasons[0] if localized_reasons else ""
    top_tip = localized_tips[0]["tip"] if localized_tips else ""

    if ood_message:
        voice_script = ood_message
    elif lang == "te":
        voice_script = (
            f"మీ నేల మరియు వాతావరణ వివరాల ప్రకారం, {crop_display} పంట {result['confidence']} శాతం నమ్మకంతో సూచించబడింది. "
            f"{top_reason} {top_tip}"
        )
    elif lang == "hi":
        voice_script = (
            f"आपकी मिट्टी और मौसम की जानकारी के अनुसार, {crop_display} की फसल {result['confidence']} प्रतिशत विश्वास के साथ सुझाई गई है। "
            f"{top_reason} {top_tip}"
        )
    else:
        voice_script = (
            f"Based on your soil and weather readings, {crop_display} is recommended with {result['confidence']} percent confidence. "
            f"{top_reason} {top_tip}"
        )

    return {
        **result,
        "language": lang,
        "speech_locale": UI_STRINGS[lang]["speech_locale"],
        "recommended_crop_name": crop_display,
        "top_predictions": localized_top,
        "feature_contributions": localized_contribs,
        "key_reasons": localized_reasons,
        "actionable_tips": localized_tips,
        "ood_message": ood_message,
        "ambiguity_message": ambiguity_message,
        "voice_script": voice_script,
    }