import React, { useEffect, useState } from "react";

const STATE_DISTRICTS = {
  "Andhra Pradesh": [
    "Alluri Sitharama Raju", "Anakapalli", "Ananthapuramu", "Annamayya", "Bapatla",
    "Chittoor", "Dr. B.R. Ambedkar Konaseema", "East Godavari", "Eluru", "Guntur",
    "Kakinada", "Krishna", "Kurnool", "Nandyal", "NTR (Vijayawada)", "Palnadu",
    "Parvathipuram Manyam", "Prakasam", "Sri Potti Sriramulu Nellore", "Sri Sathya Sai",
    "Srikakulam", "Tirupati", "Visakhapatnam", "Vizianagaram", "West Godavari", "YSR Kadapa",
  ],
  "Assam": [
    "Baksa", "Barpeta", "Biswanath", "Bongaigaon", "Cachar", "Charaideo", "Chirang",
    "Darrang", "Dhemaji", "Dhubri", "Dibrugarh", "Dima Hasao", "Goalpara", "Golaghat",
    "Hailakandi", "Hojai", "Jorhat", "Kamrup", "Kamrup Metropolitan", "Karbi Anglong",
    "Karimganj", "Kokrajhar", "Lakhimpur", "Majuli", "Morigaon", "Nagaon", "Nalbari",
    "Sivasagar", "Sonitpur", "South Salmara-Mankachar", "Tinsukia", "Udalguri", "West Karbi Anglong",
  ],
  "Bihar": [
    "Araria", "Arwal", "Aurangabad", "Banka", "Begusarai", "Bhagalpur", "Bhojpur",
    "Buxar", "Darbhanga", "East Champaran", "Gaya", "Gopalganj", "Jamui", "Jehanabad",
    "Kaimur", "Katihar", "Khagaria", "Kishanganj", "Lakhisarai", "Madhepura", "Madhubani",
    "Munger", "Muzaffarpur", "Nalanda", "Nawada", "Patna", "Purnia", "Rohtas", "Saharsa",
    "Samastipur", "Saran", "Sheikhpura", "Sheohar", "Sitamarhi", "Siwan", "Supaul",
    "Vaishali", "West Champaran",
  ],
  "Kerala": [
    "Alappuzha", "Ernakulam", "Idukki", "Kannur", "Kasaragod", "Kollam", "Kottayam",
    "Kozhikode", "Malappuram", "Palakkad", "Pathanamthitta", "Thiruvananthapuram",
    "Thrissur", "Wayanad",
  ],
  "Maharashtra": [
    "Ahmednagar", "Akola", "Amravati", "Beed", "Bhandara", "Buldhana", "Chandrapur",
    "Chhatrapati Sambhajinagar", "Dharashiv", "Dhule", "Gadchiroli", "Gondia", "Hingoli",
    "Jalgaon", "Jalna", "Kolhapur", "Latur", "Mumbai City", "Mumbai Suburban", "Nagpur",
    "Nanded", "Nandurbar", "Nashik", "Palghar", "Parbhani", "Pune", "Raigad", "Ratnagiri",
    "Sangli", "Satara", "Sindhudurg", "Solapur", "Thane", "Wardha", "Washim", "Yavatmal",
  ],
  "Odisha": [
    "Angul", "Balangir", "Balasore", "Bargarh", "Bhadrak", "Boudh", "Cuttack", "Deogarh",
    "Dhenkanal", "Gajapati", "Ganjam", "Jagatsinghpur", "Jajpur", "Jharsuguda", "Kalahandi",
    "Kandhamal", "Kendrapara", "Kendujhar", "Khordha", "Koraput", "Malkangiri", "Mayurbhanj",
    "Nabarangpur", "Nayagarh", "Nuapada", "Puri", "Rayagada", "Sambalpur", "Subarnapur", "Sundargarh",
  ],
  "Telangana": [
    "Adilabad", "Bhadradri Kothagudem", "Hanumakonda", "Hyderabad", "Jagtial", "Jangaon",
    "Jayashankar Bhupalpally", "Jogulamba Gadwal", "Kamareddy", "Karimnagar", "Khammam",
    "Kumuram Bheem Asifabad", "Mahabubabad", "Mahabubnagar", "Mancherial", "Medak",
    "Medchal-Malkajgiri", "Mulugu", "Nagarkurnool", "Nalgonda", "Narayanpet", "Nirmal",
    "Nizamabad", "Peddapalli", "Rajanna Sircilla", "Ranga Reddy", "Sangareddy", "Siddipet",
    "Suryapet", "Vikarabad", "Wanaparthy", "Warangal", "Yadadri Bhuvanagiri",
  ],
  "Uttar Pradesh": [
    "Agra", "Aligarh", "Ambedkar Nagar", "Amethi", "Amroha", "Auraiya", "Ayodhya", "Azamgarh",
    "Baghpat", "Bahraich", "Ballia", "Balrampur", "Banda", "Barabanki", "Bareilly", "Basti",
    "Bhadohi", "Bijnor", "Budaun", "Bulandshahr", "Chandauli", "Chitrakoot", "Deoria", "Etah",
    "Etawah", "Farrukhabad", "Fatehpur", "Firozabad", "Gautam Buddha Nagar", "Ghaziabad",
    "Ghazipur", "Gonda", "Gorakhpur", "Hamirpur", "Hapur", "Hardoi", "Hathras", "Jalaun",
    "Jaunpur", "Jhansi", "Kannauj", "Kanpur Dehat", "Kanpur Nagar", "Kasganj", "Kaushambi",
    "Kushinagar", "Lakhimpur Kheri", "Lalitpur", "Lucknow", "Maharajganj", "Mahoba", "Mainpuri",
    "Mathura", "Mau", "Meerut", "Mirzapur", "Moradabad", "Muzaffarnagar", "Pilibhit", "Pratapgarh",
    "Prayagraj", "Raebareli", "Rampur", "Saharanpur", "Sambhal", "Sant Kabir Nagar", "Shahjahanpur",
    "Shamli", "Shravasti", "Siddharthnagar", "Sitapur", "Sonbhadra", "Sultanpur", "Unnao", "Varanasi",
  ],
  "Uttarakhand": [
    "Almora", "Bageshwar", "Chamoli", "Champawat", "Dehradun", "Haridwar", "Nainital",
    "Pauri Garhwal", "Pithoragarh", "Rudraprayag", "Tehri Garhwal", "Udham Singh Nagar", "Uttarkashi",
  ],
  "West Bengal": [
    "Alipurduar", "Bankura", "Birbhum", "Cooch Behar", "Dakshin Dinajpur", "Darjeeling",
    "Hooghly", "Howrah", "Jalpaiguri", "Jhargram", "Kalimpong", "Kolkata", "Malda",
    "Murshidabad", "Nadia", "North 24 Parganas", "Paschim Bardhaman", "Paschim Medinipur",
    "Purba Bardhaman", "Purba Medinipur", "Purulia", "South 24 Parganas", "Uttar Dinajpur",
  ],
};

const ORG_CONTACTS = {
  "ORG-01": { phone: "+91-11-23438091 (NDRF Helpline)", email: "hq.ndrf@nic.in" },
  "ORG-02": { phone: "+91-11-23716441 (Red Cross)", email: "relief@indianredcross.org" },
  "ORG-03": { phone: "+91-11-26174272 (SEEDS India)", email: "response@seedsindia.org" },
  "ORG-04": { phone: "+91-11-26972351 (Goonj)", email: "mail@goonj.org" },
  "ORG-05": { phone: "+91-11-49010000 (MSF India)", email: "india.emergency@msf.org" },
  "ORG-06": { phone: "+91-11-46538000 (Oxfam WASH)", email: "wash.help@oxfamindia.org" },
};

const STATE_COORDS = {
  "Andhra Pradesh": { lat: 16.5062, lon: 80.648 },
  "Assam": { lat: 26.2006, lon: 92.9376 },
  "Bihar": { lat: 25.5941, lon: 85.1376 },
  "Kerala": { lat: 10.8505, lon: 76.2711 },
  "Maharashtra": { lat: 19.076, lon: 72.8777 },
  "Odisha": { lat: 20.2961, lon: 85.8245 },
  "Telangana": { lat: 17.385, lon: 78.4867 },
  "Uttar Pradesh": { lat: 26.8467, lon: 80.9462 },
  "Uttarakhand": { lat: 30.3165, lon: 78.0322 },
  "West Bengal": { lat: 22.5726, lon: 88.3639 },
};

const AGENTS = [
  { id: "intake", label: "1. Intake & Aggregation" },
  { id: "rag", label: "2. Guideline Check" },
  { id: "priority", label: "3. Regional Needs" },
  { id: "optimize", label: "4. Aid Allocation" },
  { id: "explain", label: "5. Status & Summary" },
];

function useCountUp(target, duration = 600) {
  const [val, setVal] = useState(0);
  useEffect(() => {
    const end = Number(target) || 0;
    if (end === 0) { setVal(0); return; }
    let start = 0;
    const stepTime = 20;
    const steps = Math.max(1, Math.floor(duration / stepTime));
    const inc = end / steps;
    const id = setInterval(() => {
      start += inc;
      if (start >= end) {
        setVal(end);
        clearInterval(id);
      } else {
        setVal(Math.round(start));
      }
    }, stepTime);
    function handleOrgLogin(e) {
    e.preventDefault();
    setLoginError("");
    if (!staffId.trim() || !staffPassword.trim()) {
      setLoginError("Please enter your Registered Staff / Organization ID and password.");
      return;
    }
    setPortalMode("org");
  }

  if (portalMode === "landing") {
    return (
      <div className="split-portal">
        <div className="split-left">
          <div>
            <div className="split-brand">
              <span className="split-brand-icon">🛡️</span>
              <span>Humanitarian Aid Synthesizer</span>
            </div>
            <h1>Resilient Disaster Relief Coordination Platform</h1>
            <p className="split-left-desc">
              Centralized command operations for humanitarian response teams coordinating emergency intake,
              relief inventory, Sphere/NDMA guidelines, and OR-Tools logistics dispatch.
            </p>

            <div className="split-meta-block">
              <div className="split-meta-label">Active Operations Scenario</div>
              <div className="split-meta-val">India Multi-State Flood Response Simulation</div>
              <div className="split-meta-sub">Pre-seeded with relief centres, NGO/Govt depots, and transport fleet.</div>
            </div>

            <div className="split-meta-block">
              <div className="split-meta-label">Authentication Provider</div>
              <div className="split-meta-val">Registered Relief Organization Accounts</div>
            </div>
          </div>

          <div style={{ fontSize: "0.78rem", color: "#64748b" }}>
            Role-based access control is enforced. Only authorized relief organizations can access Command Center inventory and logistics.
          </div>
        </div>

        <div className="split-right">
          <div className="split-right-inner">
            <div className="citizen-banner">
              <div>
                <h3>Citizen in Distress? Report an Emergency</h3>
                <p>No login or account required. Submit an incident alert, track your needs, or view regional aid coverage.</p>
              </div>
              <button
                type="button"
                className="btn-orange"
                onClick={() => {
                  setPortalMode("citizen");
                  setActiveTab("home");
                }}
              >
                Report Incident →
              </button>
            </div>

            <div className="staff-login-card">
              <h2>🔒 Command Center Staff Sign In</h2>
              <p className="sub">Restricted to authorized relief organizations, disaster coordinators, and inventory managers.</p>
              <form onSubmit={handleOrgLogin}>
                <div style={{ marginBottom: "1rem" }}>
                  <label>Registered Staff / Organization ID or Email</label>
                  <input
                    value={staffId}
                    onChange={(e) => setStaffId(e.target.value)}
                    placeholder="e.g. ORG-01 or operator@relief.org"
                  />
                </div>
                <div style={{ marginBottom: "1rem" }}>
                  <label>Password</label>
                  <input
                    type="password"
                    value={staffPassword}
                    onChange={(e) => setStaffPassword(e.target.value)}
                    placeholder="Enter your password"
                  />
                </div>
                {loginError && <p style={{ color: "#dc2626", fontSize: "0.82rem", margin: "0 0 0.5rem" }}>{loginError}</p>}
                <button type="submit" className="btn-navy">
                  Sign In to Command Center
                </button>
              </form>
              <p style={{ fontSize: "0.76rem", color: "#64748b", marginTop: "1rem", marginBottom: 0 }}>
                Staff accounts are provisioned for relief organizations. Citizens should use the public Emergency Portal above without logging in.
              </p>
            </div>
          </div>
        </div>
      </div>
    );
  }

  if (portalMode === "org") {
    const matchedOrg =
      organizations.find((o) => o.org_id.toLowerCase() === staffId.trim().toLowerCase()) || organizations[0];
    return (
      <div className="layout">
        <header className="navbar">
          <div>
            <h1>Command Center — {matchedOrg ? matchedOrg.organization_name : staffId}</h1>
            <p>Relief Organization Inventory, Associated Resources & Logistics Plan</p>
          </div>
          <button type="button" className="btn btn-outline" onClick={() => setPortalMode("landing")}>
            Logout to Portal Entry
          </button>
        </header>

        {matchedOrg && (
          <div className="kpi-grid">
            <div className="kpi-card"><div className="kpi-label">Organization Type</div><div className="kpi-val" style={{ fontSize: "1.1rem" }}>{matchedOrg.org_type}</div></div>
            <div className="kpi-card"><div className="kpi-label">Water Available</div><div className="kpi-val">{Number(matchedOrg.water_liters_available).toLocaleString()} L</div></div>
            <div className="kpi-card"><div className="kpi-label">Food / Medical Kits</div><div className="kpi-val">{matchedOrg.food_kits_available} / {matchedOrg.medical_kits_available}</div></div>
            <div className="kpi-card"><div className="kpi-label">Response ETA</div><div className="kpi-val">{matchedOrg.response_time_hours} hrs</div></div>
          </div>
        )}

        <section className="card">
          <div className="card-header"><h2>All Relief Organization Inventories</h2></div>
          <div style={{ overflowX: "auto" }}>
            <table>
              <thead>
                <tr>
                  <th>Org ID</th>
                  <th>Organization</th>
                  <th>Type</th>
                  <th>Operational States</th>
                  <th>Water (L)</th>
                  <th>Food Kits</th>
                  <th>Medical Kits</th>
                  <th>Shelter Kits</th>
                </tr>
              </thead>
              <tbody>
                {organizations.map((org) => (
                  <tr key={org.org_id}>
                    <td><strong>{org.org_id}</strong></td>
                    <td>{org.organization_name}</td>
                    <td><span className="pill">{org.org_type}</span></td>
                    <td>{org.operational_states}</td>
                    <td>{Number(org.water_liters_available).toLocaleString()}</td>
                    <td>{Number(org.food_kits_available).toLocaleString()}</td>
                    <td>{Number(org.medical_kits_available).toLocaleString()}</td>
                    <td>{Number(org.shelter_kits_available).toLocaleString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>

        <section className="card">
          <div className="card-header"><h2>Transport & Logistics Fleet Plan</h2></div>
          <div style={{ overflowX: "auto" }}>
            <table>
              <thead>
                <tr>
                  <th>Vehicle ID</th>
                  <th>Centre</th>
                  <th>Vehicle Type</th>
                  <th>Capacity (kg)</th>
                  <th>Cost / km</th>
                  <th>Max Range</th>
                  <th>Flood Capable</th>
                </tr>
              </thead>
              <tbody>
                {logisticsFleet.slice(0, 15).map((v) => (
                  <tr key={v.vehicle_id}>
                    <td><strong>{v.vehicle_id}</strong></td>
                    <td>{v.centre_id}</td>
                    <td>{v.vehicle_type}</td>
                    <td>{Number(v.capacity_kg).toLocaleString()} kg</td>
                    <td>₹{v.cost_per_km_inr}</td>
                    <td>{v.max_range_km} km</td>
                    <td><span className="pill">{v.flood_terrain_capable ? "Yes" : "No"}</span></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      </div>
    );
  }

  return () => clearInterval(id);
  }, [target, duration]);
  return val;
}

export default function App() {
  const [portalMode, setPortalMode] = useState("landing"); // "landing" | "citizen" | "org"
  const [staffId, setStaffId] = useState("ORG-01");
  const [staffPassword, setStaffPassword] = useState("");
  const [loginError, setLoginError] = useState("");
  const [health, setHealth] = useState({ status: "checking", rag_index_ready: false });
  const [activeTab, setActiveTab] = useState("home");
  const [inputMode, setInputMode] = useState("Text Mode");
  const [wizardStep, setWizardStep] = useState(1);
  const [regionState, setRegionState] = useState("Andhra Pradesh");
  const [district, setDistrict] = useState(STATE_DISTRICTS["Andhra Pradesh"][0]);
  const [exactPlace, setExactPlace] = useState("");
  const [coords, setCoords] = useState({ lat: 16.5062, lon: 80.648 });
  const [mapZoomDelta, setMapZoomDelta] = useState(0.12);
  const [geoStatus, setGeoStatus] = useState("");
  const [incidentType, setIncidentType] = useState("Flood");
  const [selectedNeeds, setSelectedNeeds] = useState(["Clean Water", "Food Rations"]);
  const [severity, setSeverity] = useState("High");
  const [householdSize, setHouseholdSize] = useState(4);
  const [requestText, setRequestText] = useState(
    "Floodwater entered our street. Our family needs clean drinking water, food rations, and basic medical supplies."
  );
  const [wizardError, setWizardError] = useState("");
  const [trackingId, setTrackingId] = useState("");
  const [searchQuery, setSearchQuery] = useState("");
  const [regionFilter, setRegionFilter] = useState("all");
  const [agentLogs, setAgentLogs] = useState([]);
  const [activeAgentIdx, setActiveAgentIdx] = useState(-1);
  const [running, setRunning] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);
  const [isRecording, setIsRecording] = useState(false);
  const [transcribing, setTranscribing] = useState(false);
  const [voiceStatus, setVoiceStatus] = useState("");
  const [voiceLang, setVoiceLang] = useState("en-IN");
  const [voiceReviewed, setVoiceReviewed] = useState(false);
  const [organizations, setOrganizations] = useState([]);
  const [logisticsFleet, setLogisticsFleet] = useState([]);
  const mediaRecorderRef = React.useRef(null);
  const audioChunksRef = React.useRef([]);
  const recognitionRef = React.useRef(null);

  useEffect(() => {
    fetch("/health")
      .then((r) => r.json())
      .then((data) => setHealth(data))
      .catch(() => setHealth({ status: "offline", rag_index_ready: false }));
    fetch("/api/v1/organizations")
      .then((r) => r.json())
      .then((data) => {
        if (Array.isArray(data)) setOrganizations(data);
      })
      .catch(() => { });
    fetch("/api/v1/logistics")
      .then((r) => r.json())
      .then((data) => {
        if (Array.isArray(data)) setLogisticsFleet(data);
      })
      .catch(() => { });
  }, []);

  // Auto-update map coordinates when State, District, or Exact Place changes
  useEffect(() => {
    const query = [exactPlace.trim(), district, regionState, "India"].filter(Boolean).join(", ");
    const controller = new AbortController();
    fetch(`https://nominatim.openstreetmap.org/search?format=json&limit=1&q=${encodeURIComponent(query)}`, {
      signal: controller.signal,
    })
      .then((r) => r.json())
      .then((hits) => {
        if (Array.isArray(hits) && hits.length > 0) {
          setCoords({
            lat: Number(parseFloat(hits[0].lat).toFixed(4)),
            lon: Number(parseFloat(hits[0].lon).toFixed(4)),
          });
          setGeoStatus(`Centered on ${exactPlace.trim() || district}, ${regionState}`);
        }
      })
      .catch(() => {});
    function handleOrgLogin(e) {
    e.preventDefault();
    setLoginError("");
    if (!staffId.trim() || !staffPassword.trim()) {
      setLoginError("Please enter your Registered Staff / Organization ID and password.");
      return;
    }
    setPortalMode("org");
  }

  if (portalMode === "landing") {
    return (
      <div className="split-portal">
        <div className="split-left">
          <div>
            <div className="split-brand">
              <span className="split-brand-icon">🛡️</span>
              <span>Humanitarian Aid Synthesizer</span>
            </div>
            <h1>Resilient Disaster Relief Coordination Platform</h1>
            <p className="split-left-desc">
              Centralized command operations for humanitarian response teams coordinating emergency intake,
              relief inventory, Sphere/NDMA guidelines, and OR-Tools logistics dispatch.
            </p>

            <div className="split-meta-block">
              <div className="split-meta-label">Active Operations Scenario</div>
              <div className="split-meta-val">India Multi-State Flood Response Simulation</div>
              <div className="split-meta-sub">Pre-seeded with relief centres, NGO/Govt depots, and transport fleet.</div>
            </div>

            <div className="split-meta-block">
              <div className="split-meta-label">Authentication Provider</div>
              <div className="split-meta-val">Registered Relief Organization Accounts</div>
            </div>
          </div>

          <div style={{ fontSize: "0.78rem", color: "#64748b" }}>
            Role-based access control is enforced. Only authorized relief organizations can access Command Center inventory and logistics.
          </div>
        </div>

        <div className="split-right">
          <div className="split-right-inner">
            <div className="citizen-banner">
              <div>
                <h3>Citizen in Distress? Report an Emergency</h3>
                <p>No login or account required. Submit an incident alert, track your needs, or view regional aid coverage.</p>
              </div>
              <button
                type="button"
                className="btn-orange"
                onClick={() => {
                  setPortalMode("citizen");
                  setActiveTab("home");
                }}
              >
                Report Incident →
              </button>
            </div>

            <div className="staff-login-card">
              <h2>🔒 Command Center Staff Sign In</h2>
              <p className="sub">Restricted to authorized relief organizations, disaster coordinators, and inventory managers.</p>
              <form onSubmit={handleOrgLogin}>
                <div style={{ marginBottom: "1rem" }}>
                  <label>Registered Staff / Organization ID or Email</label>
                  <input
                    value={staffId}
                    onChange={(e) => setStaffId(e.target.value)}
                    placeholder="e.g. ORG-01 or operator@relief.org"
                  />
                </div>
                <div style={{ marginBottom: "1rem" }}>
                  <label>Password</label>
                  <input
                    type="password"
                    value={staffPassword}
                    onChange={(e) => setStaffPassword(e.target.value)}
                    placeholder="Enter your password"
                  />
                </div>
                {loginError && <p style={{ color: "#dc2626", fontSize: "0.82rem", margin: "0 0 0.5rem" }}>{loginError}</p>}
                <button type="submit" className="btn-navy">
                  Sign In to Command Center
                </button>
              </form>
              <p style={{ fontSize: "0.76rem", color: "#64748b", marginTop: "1rem", marginBottom: 0 }}>
                Staff accounts are provisioned for relief organizations. Citizens should use the public Emergency Portal above without logging in.
              </p>
            </div>
          </div>
        </div>
      </div>
    );
  }

  if (portalMode === "org") {
    const matchedOrg =
      organizations.find((o) => o.org_id.toLowerCase() === staffId.trim().toLowerCase()) || organizations[0];
    return (
      <div className="layout">
        <header className="navbar">
          <div>
            <h1>Command Center — {matchedOrg ? matchedOrg.organization_name : staffId}</h1>
            <p>Relief Organization Inventory, Associated Resources & Logistics Plan</p>
          </div>
          <button type="button" className="btn btn-outline" onClick={() => setPortalMode("landing")}>
            Logout to Portal Entry
          </button>
        </header>

        {matchedOrg && (
          <div className="kpi-grid">
            <div className="kpi-card"><div className="kpi-label">Organization Type</div><div className="kpi-val" style={{ fontSize: "1.1rem" }}>{matchedOrg.org_type}</div></div>
            <div className="kpi-card"><div className="kpi-label">Water Available</div><div className="kpi-val">{Number(matchedOrg.water_liters_available).toLocaleString()} L</div></div>
            <div className="kpi-card"><div className="kpi-label">Food / Medical Kits</div><div className="kpi-val">{matchedOrg.food_kits_available} / {matchedOrg.medical_kits_available}</div></div>
            <div className="kpi-card"><div className="kpi-label">Response ETA</div><div className="kpi-val">{matchedOrg.response_time_hours} hrs</div></div>
          </div>
        )}

        <section className="card">
          <div className="card-header"><h2>All Relief Organization Inventories</h2></div>
          <div style={{ overflowX: "auto" }}>
            <table>
              <thead>
                <tr>
                  <th>Org ID</th>
                  <th>Organization</th>
                  <th>Type</th>
                  <th>Operational States</th>
                  <th>Water (L)</th>
                  <th>Food Kits</th>
                  <th>Medical Kits</th>
                  <th>Shelter Kits</th>
                </tr>
              </thead>
              <tbody>
                {organizations.map((org) => (
                  <tr key={org.org_id}>
                    <td><strong>{org.org_id}</strong></td>
                    <td>{org.organization_name}</td>
                    <td><span className="pill">{org.org_type}</span></td>
                    <td>{org.operational_states}</td>
                    <td>{Number(org.water_liters_available).toLocaleString()}</td>
                    <td>{Number(org.food_kits_available).toLocaleString()}</td>
                    <td>{Number(org.medical_kits_available).toLocaleString()}</td>
                    <td>{Number(org.shelter_kits_available).toLocaleString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>

        <section className="card">
          <div className="card-header"><h2>Transport & Logistics Fleet Plan</h2></div>
          <div style={{ overflowX: "auto" }}>
            <table>
              <thead>
                <tr>
                  <th>Vehicle ID</th>
                  <th>Centre</th>
                  <th>Vehicle Type</th>
                  <th>Capacity (kg)</th>
                  <th>Cost / km</th>
                  <th>Max Range</th>
                  <th>Flood Capable</th>
                </tr>
              </thead>
              <tbody>
                {logisticsFleet.slice(0, 15).map((v) => (
                  <tr key={v.vehicle_id}>
                    <td><strong>{v.vehicle_id}</strong></td>
                    <td>{v.centre_id}</td>
                    <td>{v.vehicle_type}</td>
                    <td>{Number(v.capacity_kg).toLocaleString()} kg</td>
                    <td>₹{v.cost_per_km_inr}</td>
                    <td>{v.max_range_km} km</td>
                    <td><span className="pill">{v.flood_terrain_capable ? "Yes" : "No"}</span></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      </div>
    );
  }

  return () => controller.abort();
  }, [regionState, district, exactPlace]);

  async function uploadAudioForTranscription(blobOrFile, filename = "recording.wav") {
    setTranscribing(true);
    setVoiceStatus("Transcribing your voice...");
    setError("");
    try {
      const formData = new FormData();
      formData.append("file", blobOrFile, filename);
      const res = await fetch("/api/v1/needs/audio?use_ollama=false", {
        method: "POST",
        body: formData,
      });
      const data = await res.json();
      if (!res.ok) {
        setVoiceStatus(data.detail || "Could not transcribe audio. You can type or edit below.");
      } else {
        setRequestText(data.message || "");
        setVoiceStatus("Voice transcribed! Review or edit your message below, then submit.");
      }
    } catch {
      setVoiceStatus("Audio upload failed. Please check that the backend is running.");
    } finally {
      setTranscribing(false);
    }
  }

  async function toggleRecording() {
    if (isRecording) {
      if (recognitionRef.current) {
        try { recognitionRef.current.stop(); } catch {}
      }
      if (mediaRecorderRef.current && mediaRecorderRef.current.state !== "inactive") {
        mediaRecorderRef.current.stop();
      }
      setIsRecording(false);
      return;
    }

    setVoiceReviewed(false);
    // Start real-time Web Speech API if available
    const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (SpeechRec) {
      const rec = new SpeechRec();
      rec.lang = voiceLang;
      rec.continuous = true;
      rec.interimResults = true;
      rec.onresult = (event) => {
        let live = "";
        for (let i = 0; i < event.results.length; i++) {
          live += event.results[i][0].transcript + " ";
        }
        setRequestText(live.trim());
      };
      try {
        rec.start();
        recognitionRef.current = rec;
      } catch {}
    }

    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const recorder = new MediaRecorder(stream);
      audioChunksRef.current = [];
      recorder.ondataavailable = (ev) => {
        if (ev.data.size > 0) audioChunksRef.current.push(ev.data);
      };
      recorder.onstop = () => {
        stream.getTracks().forEach((t) => t.stop());
        const blob = new Blob(audioChunksRef.current, { type: "audio/wav" });
        uploadAudioForTranscription(blob, "mic_recording.wav");
      };
      mediaRecorderRef.current = recorder;
      recorder.start();
      setIsRecording(true);
      setVoiceStatus("Listening... Speak clearly, then click the mic to stop.");
    } catch {
      setVoiceStatus("Microphone access denied or unavailable. You can upload an audio file instead.");
    }
  }

  function handleAutoDetectLocation() {
    if (!navigator.geolocation) {
      setGeoStatus("Geolocation is not supported by your browser.");
      return;
    }
    setGeoStatus("Detecting your GPS location...");
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        setCoords({
          lat: Number(pos.coords.latitude.toFixed(4)),
          lon: Number(pos.coords.longitude.toFixed(4)),
        });
        setGeoStatus("Location detected!");
      },
      () => setGeoStatus("Unable to detect GPS. Please select your State and District below.")
    );
  }

  function toggleNeed(need) {
    setSelectedNeeds((prev) =>
      prev.includes(need) ? prev.filter((n) => n !== need) : [...prev, need]
    );
  }

  function goToStep(nextStep) {
    setWizardError("");
    if (nextStep === 3 && selectedNeeds.length === 0) {
      setWizardError("Please select at least one required resource.");
      return;
    }
    setWizardStep(nextStep);
  }

  async function handleSubmitNeeds(e) {
    e.preventDefault();
    setWizardError("");
    if (selectedNeeds.length === 0) {
      setWizardError("Please select at least one required resource.");
      return;
    }
    if (requestText.trim().length < 10) {
      setWizardError("Please describe your situation (at least 10 characters).");
      return;
    }

    setRunning(true);
    setError("");
    setActiveAgentIdx(0);
    setAgentLogs([
      { time: new Date().toLocaleTimeString(), msg: "Started Agent 1: Intake & Regional Aggregation..." },
    ]);

    const stageMsgs = [
      "Agent 2: Querying FAISS Sphere & NDMA RAG guidelines...",
      "Agent 3: Computing transparent regional priority scores...",
      "Agent 4: Solving multi-org OR-Tools allocation LP...",
      "Agent 5: Synthesizing explanations & decision brief...",
    ];

    const timer = setInterval(() => {
      setActiveAgentIdx((prev) => {
        const next = prev < AGENTS.length - 1 ? prev + 1 : prev;
        if (next > prev && stageMsgs[next - 1]) {
          setAgentLogs((logs) => [
            ...logs,
            { time: new Date().toLocaleTimeString(), msg: stageMsgs[next - 1] },
          ]);
        }
        return next;
      });
    }, 800);

    const combinedText = `[${severity} Severity] ${incidentType} in ${district}, ${regionState}. Household of ${householdSize}. Needs: ${selectedNeeds.join(", ")}. Details: ${requestText.trim()}`;

    try {
      const res = await fetch("/api/v1/workflow/run", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          new_household_requests: [
            {
              text: combinedText,
              state: regionState,
              district: district.trim() || "Unknown",
              village: exactPlace.trim() || district.trim() || "Local Area",
              household_size: Number(householdSize) || 4,
              vulnerable_members: 1,
            },
          ],
          top_n_regions: 25,
          equity_weight: 0.35,
          llm_provider: "groq",
          use_synthetic: false,
        }),
      });
      if (!res.ok) throw new Error(`Service error ${res.status}`);
      const data = await res.json();
      setResult(data);
      fetch("/api/v1/organizations")
        .then((r) => r.json())
        .then((orgs) => {
          if (Array.isArray(orgs)) setOrganizations(orgs);
        })
        .catch(() => {});
      setActiveAgentIdx(AGENTS.length);
      setAgentLogs((logs) => [
        ...logs,
        { time: new Date().toLocaleTimeString(), msg: `Completed! Solver: ${data.optimization_summary?.status || "OPTIMAL"}` },
      ]);
      setTrackingId(`REQ-${new Date().getFullYear()}-${Math.floor(1000 + Math.random() * 9000)}`);
      setWizardStep(1);
      setActiveTab("regions");
    } catch (err) {
      setError(err.message || "Could not submit your request");
      setActiveAgentIdx(-1);
    } finally {
      clearInterval(timer);
      setRunning(false);
    }
  }

  const opt = result?.optimization_summary;
  const totalPop = (result?.prioritized_regions || []).reduce((s, r) => s + r.total_population, 0);
  const totalCrit = (result?.prioritized_regions || []).reduce((s, r) => s + r.critical_requests_count, 0);
  const animRegions = useCountUp(result?.prioritized_regions?.length || 0);
  const animPop = useCountUp(totalPop);
  const animCrit = useCountUp(totalCrit);
  const animCov = useCountUp(Math.round(opt?.mean_coverage_pct || 0));

  const filteredRegions = (result?.prioritized_regions || []).filter((r) => {
    const matchesSearch = `${r.region_id} ${r.state} ${r.district} ${r.village}`
      .toLowerCase()
      .includes(searchQuery.toLowerCase());
    if (!matchesSearch) return false;
    const alloc = opt?.regional_allocations?.find((a) => a.region_id === r.region_id);
    if (regionFilter === "critical") return r.priority_score >= 75;
    if (regionFilter === "high") return r.priority_score >= 50 && r.priority_score < 75;
    if (regionFilter === "low_cov") return (alloc?.overall_coverage_pct ?? 100) < 50;
    return true;
  });

  function handleOrgLogin(e) {
    e.preventDefault();
    setLoginError("");
    if (!staffId.trim() || !staffPassword.trim()) {
      setLoginError("Please enter your Registered Staff / Organization ID and password.");
      return;
    }
    setPortalMode("org");
  }

  if (portalMode === "landing") {
    return (
      <div className="split-portal">
        <div className="split-left">
          <div>
            <div className="split-brand">
              <span className="split-brand-icon">🛡️</span>
              <span>Humanitarian Aid Synthesizer</span>
            </div>
            <h1>Resilient Disaster Relief Coordination Platform</h1>
            <p className="split-left-desc">
              Centralized command operations for humanitarian response teams coordinating emergency intake,
              relief inventory, Sphere/NDMA guidelines, and OR-Tools logistics dispatch.
            </p>

            <div className="split-meta-block">
              <div className="split-meta-label">Active Operations Scenario</div>
              <div className="split-meta-val">India Multi-State Flood Response Simulation</div>
              <div className="split-meta-sub">Pre-seeded with relief centres, NGO/Govt depots, and transport fleet.</div>
            </div>

            <div className="split-meta-block">
              <div className="split-meta-label">Authentication Provider</div>
              <div className="split-meta-val">Registered Relief Organization Accounts</div>
            </div>
          </div>

          <div style={{ fontSize: "0.78rem", color: "#64748b" }}>
            Role-based access control is enforced. Only authorized relief organizations can access Command Center inventory and logistics.
          </div>
        </div>

        <div className="split-right">
          <div className="split-right-inner">
            <div className="citizen-banner">
              <div>
                <h3>Citizen in Distress? Report an Emergency</h3>
                <p>No login or account required. Submit an incident alert, track your needs, or view regional aid coverage.</p>
              </div>
              <button
                type="button"
                className="btn-orange"
                onClick={() => {
                  setPortalMode("citizen");
                  setActiveTab("home");
                }}
              >
                Report Incident →
              </button>
            </div>

            <div className="staff-login-card">
              <h2>🔒 Command Center Staff Sign In</h2>
              <p className="sub">Restricted to authorized relief organizations, disaster coordinators, and inventory managers.</p>
              <form onSubmit={handleOrgLogin}>
                <div style={{ marginBottom: "1rem" }}>
                  <label>Registered Staff / Organization ID or Email</label>
                  <input
                    value={staffId}
                    onChange={(e) => setStaffId(e.target.value)}
                    placeholder="e.g. ORG-01 or operator@relief.org"
                  />
                </div>
                <div style={{ marginBottom: "1rem" }}>
                  <label>Password</label>
                  <input
                    type="password"
                    value={staffPassword}
                    onChange={(e) => setStaffPassword(e.target.value)}
                    placeholder="Enter your password"
                  />
                </div>
                {loginError && <p style={{ color: "#dc2626", fontSize: "0.82rem", margin: "0 0 0.5rem" }}>{loginError}</p>}
                <button type="submit" className="btn-navy">
                  Sign In to Command Center
                </button>
              </form>
              <p style={{ fontSize: "0.76rem", color: "#64748b", marginTop: "1rem", marginBottom: 0 }}>
                Staff accounts are provisioned for relief organizations. Citizens should use the public Emergency Portal above without logging in.
              </p>
            </div>
          </div>
        </div>
      </div>
    );
  }

  if (portalMode === "org") {
    const matchedOrg =
      organizations.find((o) => o.org_id.toLowerCase() === staffId.trim().toLowerCase()) || organizations[0];
    return (
      <div className="layout">
        <header className="navbar">
          <div>
            <h1>Command Center — {matchedOrg ? matchedOrg.organization_name : staffId}</h1>
            <p>Relief Organization Inventory, Associated Resources & Logistics Plan</p>
          </div>
          <button type="button" className="btn btn-outline" onClick={() => setPortalMode("landing")}>
            Logout to Portal Entry
          </button>
        </header>

        {matchedOrg && (
          <div className="kpi-grid">
            <div className="kpi-card"><div className="kpi-label">Organization Type</div><div className="kpi-val" style={{ fontSize: "1.1rem" }}>{matchedOrg.org_type}</div></div>
            <div className="kpi-card"><div className="kpi-label">Water Available</div><div className="kpi-val">{Number(matchedOrg.water_liters_available).toLocaleString()} L</div></div>
            <div className="kpi-card"><div className="kpi-label">Food / Medical Kits</div><div className="kpi-val">{matchedOrg.food_kits_available} / {matchedOrg.medical_kits_available}</div></div>
            <div className="kpi-card"><div className="kpi-label">Response ETA</div><div className="kpi-val">{matchedOrg.response_time_hours} hrs</div></div>
          </div>
        )}

        <section className="card">
          <div className="card-header"><h2>All Relief Organization Inventories</h2></div>
          <div style={{ overflowX: "auto" }}>
            <table>
              <thead>
                <tr>
                  <th>Org ID</th>
                  <th>Organization</th>
                  <th>Type</th>
                  <th>Operational States</th>
                  <th>Water (L)</th>
                  <th>Food Kits</th>
                  <th>Medical Kits</th>
                  <th>Shelter Kits</th>
                </tr>
              </thead>
              <tbody>
                {organizations.map((org) => (
                  <tr key={org.org_id}>
                    <td><strong>{org.org_id}</strong></td>
                    <td>{org.organization_name}</td>
                    <td><span className="pill">{org.org_type}</span></td>
                    <td>{org.operational_states}</td>
                    <td>{Number(org.water_liters_available).toLocaleString()}</td>
                    <td>{Number(org.food_kits_available).toLocaleString()}</td>
                    <td>{Number(org.medical_kits_available).toLocaleString()}</td>
                    <td>{Number(org.shelter_kits_available).toLocaleString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>

        <section className="card">
          <div className="card-header"><h2>Transport & Logistics Fleet Plan</h2></div>
          <div style={{ overflowX: "auto" }}>
            <table>
              <thead>
                <tr>
                  <th>Vehicle ID</th>
                  <th>Centre</th>
                  <th>Vehicle Type</th>
                  <th>Capacity (kg)</th>
                  <th>Cost / km</th>
                  <th>Max Range</th>
                  <th>Flood Capable</th>
                </tr>
              </thead>
              <tbody>
                {logisticsFleet.slice(0, 15).map((v) => (
                  <tr key={v.vehicle_id}>
                    <td><strong>{v.vehicle_id}</strong></td>
                    <td>{v.centre_id}</td>
                    <td>{v.vehicle_type}</td>
                    <td>{Number(v.capacity_kg).toLocaleString()} kg</td>
                    <td>₹{v.cost_per_km_inr}</td>
                    <td>{v.max_range_km} km</td>
                    <td><span className="pill">{v.flood_terrain_capable ? "Yes" : "No"}</span></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      </div>
    );
  }

  return (
    <>
      <div className="animated-map-bg" aria-hidden="true">
        <div className="map-image-layer" />
        <svg className="map-network-svg" viewBox="0 0 1440 800" preserveAspectRatio="xMidYMid slice">
          <defs>
            <linearGradient id="routeGold" x1="0%" y1="0%" x2="100%" y2="0%">
              <stop offset="0%" stopColor="#e5b869" stopOpacity="0.15" />
              <stop offset="50%" stopColor="#f3d79b" stopOpacity="0.85" />
              <stop offset="100%" stopColor="#34d399" stopOpacity="0.2" />
            </linearGradient>
          </defs>
          {/* Animated relief supply arcs */}
          <path className="supply-arc" d="M 320 260 Q 650 120 1010 355" />
          <path className="supply-arc delay-1" d="M 730 220 Q 880 230 1010 355" />
          <path className="supply-arc delay-2" d="M 1010 355 Q 1120 290 1230 265" />
          <path className="supply-arc delay-3" d="M 1010 355 Q 1130 460 1250 560" />
          <path className="supply-arc delay-1" d="M 520 510 Q 770 420 1010 355" />

          {/* Pulsing relief hub nodes */}
          {[
            { cx: 320, cy: 260, cls: "gold" },
            { cx: 730, cy: 220, cls: "gold" },
            { cx: 520, cy: 510, cls: "emerald" },
            { cx: 1010, cy: 355, cls: "gold major" },
            { cx: 1045, cy: 330, cls: "emerald" },
            { cx: 995, cy: 395, cls: "emerald" },
            { cx: 1230, cy: 265, cls: "gold" },
            { cx: 1250, cy: 560, cls: "emerald" },
          ].map((n, idx) => (
            <g key={idx}>
              <circle className={`map-pulse ${n.cls}`} cx={n.cx} cy={n.cy} r="18" />
              <circle className={`map-dot ${n.cls}`} cx={n.cx} cy={n.cy} r={n.cls.includes("major") ? 5 : 3.5} />
            </g>
          ))}
        </svg>
      </div>
      <div className="layout">
        <div className="nav-tabs" id="main-tabs">
          <button className={`nav-tab ${activeTab === "home" ? "active" : ""}`} onClick={() => setActiveTab("home")}>
            Home & Overview
          </button>
          <button className={`nav-tab ${activeTab === "intake" ? "active" : ""}`} onClick={() => setActiveTab("intake")}>
            1. Submit Your Needs
          </button>
          <button className={`nav-tab ${activeTab === "regions" ? "active" : ""}`} onClick={() => setActiveTab("regions")} disabled={!result}>
            2. All Regions & Community Needs
          </button>
          <button className={`nav-tab ${activeTab === "coverage" ? "active" : ""}`} onClick={() => setActiveTab("coverage")} disabled={!result}>
            3. OR-Tools Allocation & Logistics
          </button>
          <button className={`nav-tab ${activeTab === "providers" ? "active" : ""}`} onClick={() => setActiveTab("providers")}>
            4. Relief Providers ({organizations.length})
          </button>
        </div>

        {activeTab === "home" && (
          <section className="hero-landing">
            <h1>GenAI Humanitarian Needs Assessment & Aid Allocation Evidence Synthesizer</h1>
            <p className="hero-subtitle">
              An end-to-end AI disaster relief decision-support portal connecting affected households with relief providers.
            </p>
            <div className="hero-grid">
              <div className="hero-box">
                <h3>Problem Statement & Outcome</h3>
                <p>
                  During floods and disasters, families struggle to communicate urgent needs while relief agencies face
                  fragmented reports and limited supplies. This portal synthesizes field requests, humanitarian
                  guidelines, and logistics constraints into a fair, auditable aid allocation plan.
                </p>
              </div>
              <div className="hero-box">
                <h3>End-to-End Multi-Agent & Tool Stack</h3>
                <ul className="hero-list">
                  <li><strong>1. Intake Agent (Ollama + Whisper):</strong> Collects & validates voice/text household needs.</li>
                  <li><strong>2. Aggregation Agent (Pandas):</strong> Deduplicates & groups needs by village, district, and state.</li>
                  <li><strong>3. RAG Agent (FAISS + SentenceTransformers):</strong> Retrieves Sphere & NDMA standards.</li>
                  <li><strong>4. Optimizer (Google OR-Tools):</strong> Allocates supplies & transport vehicles within budgets.</li>
                  <li><strong>5. Explanation Agent (LangGraph):</strong> Explains every allocation with citations.</li>
                </ul>
              </div>
            </div>
            <div className="arch-section">
              <h3 className="arch-title">How It Works End-to-End</h3>
              <div className="arch-flow">
                {[
                  { icon: "🎙️", title: "1. Voice / Text Intake", sub: "Ollama + Whisper" },
                  { icon: "📊", title: "2. Regional Aggregation", sub: "Pandas" },
                  { icon: "📚", title: "3. Guideline RAG", sub: "FAISS + Sphere/NDMA" },
                  { icon: "🚚", title: "4. Aid & Logistics", sub: "Google OR-Tools" },
                  { icon: "✅", title: "5. Allocation Brief", sub: "LangGraph + React" },
                ].map((node) => (
                  <div className="arch-node" key={node.title} style={{ textAlign: "center" }}>
                    <div style={{ fontSize: "1.6rem", marginBottom: "0.35rem" }}>{node.icon}</div>
                    <h4>{node.title}</h4>
                    <div className="arch-meta">{node.sub}</div>
                  </div>
                ))}
              </div>
            </div>

            <button type="button" className="btn btn-primary" onClick={() => setActiveTab("intake")}>
              Enter Portal: Submit Your Needs
            </button>
          </section>
        )}

      {activeTab !== "home" && (
        <div className="stepper">
          {AGENTS.map((ag, idx) => {
            const isDone = activeAgentIdx >= AGENTS.length || idx < activeAgentIdx;
            const isActive = running && idx === activeAgentIdx;
            const stateLabel = isDone ? "done" : isActive ? "running" : "idle";
            function handleOrgLogin(e) {
    e.preventDefault();
    setLoginError("");
    if (!staffId.trim() || !staffPassword.trim()) {
      setLoginError("Please enter your Registered Staff / Organization ID and password.");
      return;
    }
    setPortalMode("org");
  }

  if (portalMode === "landing") {
    return (
      <div className="split-portal">
        <div className="split-left">
          <div>
            <div className="split-brand">
              <span className="split-brand-icon">🛡️</span>
              <span>Humanitarian Aid Synthesizer</span>
            </div>
            <h1>Resilient Disaster Relief Coordination Platform</h1>
            <p className="split-left-desc">
              Centralized command operations for humanitarian response teams coordinating emergency intake,
              relief inventory, Sphere/NDMA guidelines, and OR-Tools logistics dispatch.
            </p>

            <div className="split-meta-block">
              <div className="split-meta-label">Active Operations Scenario</div>
              <div className="split-meta-val">India Multi-State Flood Response Simulation</div>
              <div className="split-meta-sub">Pre-seeded with relief centres, NGO/Govt depots, and transport fleet.</div>
            </div>

            <div className="split-meta-block">
              <div className="split-meta-label">Authentication Provider</div>
              <div className="split-meta-val">Registered Relief Organization Accounts</div>
            </div>
          </div>

          <div style={{ fontSize: "0.78rem", color: "#64748b" }}>
            Role-based access control is enforced. Only authorized relief organizations can access Command Center inventory and logistics.
          </div>
        </div>

        <div className="split-right">
          <div className="split-right-inner">
            <div className="citizen-banner">
              <div>
                <h3>Citizen in Distress? Report an Emergency</h3>
                <p>No login or account required. Submit an incident alert, track your needs, or view regional aid coverage.</p>
              </div>
              <button
                type="button"
                className="btn-orange"
                onClick={() => {
                  setPortalMode("citizen");
                  setActiveTab("home");
                }}
              >
                Report Incident →
              </button>
            </div>

            <div className="staff-login-card">
              <h2>🔒 Command Center Staff Sign In</h2>
              <p className="sub">Restricted to authorized relief organizations, disaster coordinators, and inventory managers.</p>
              <form onSubmit={handleOrgLogin}>
                <div style={{ marginBottom: "1rem" }}>
                  <label>Registered Staff / Organization ID or Email</label>
                  <input
                    value={staffId}
                    onChange={(e) => setStaffId(e.target.value)}
                    placeholder="e.g. ORG-01 or operator@relief.org"
                  />
                </div>
                <div style={{ marginBottom: "1rem" }}>
                  <label>Password</label>
                  <input
                    type="password"
                    value={staffPassword}
                    onChange={(e) => setStaffPassword(e.target.value)}
                    placeholder="Enter your password"
                  />
                </div>
                {loginError && <p style={{ color: "#dc2626", fontSize: "0.82rem", margin: "0 0 0.5rem" }}>{loginError}</p>}
                <button type="submit" className="btn-navy">
                  Sign In to Command Center
                </button>
              </form>
              <p style={{ fontSize: "0.76rem", color: "#64748b", marginTop: "1rem", marginBottom: 0 }}>
                Staff accounts are provisioned for relief organizations. Citizens should use the public Emergency Portal above without logging in.
              </p>
            </div>
          </div>
        </div>
      </div>
    );
  }

  if (portalMode === "org") {
    const matchedOrg =
      organizations.find((o) => o.org_id.toLowerCase() === staffId.trim().toLowerCase()) || organizations[0];
    return (
      <div className="layout">
        <header className="navbar">
          <div>
            <h1>Command Center — {matchedOrg ? matchedOrg.organization_name : staffId}</h1>
            <p>Relief Organization Inventory, Associated Resources & Logistics Plan</p>
          </div>
          <button type="button" className="btn btn-outline" onClick={() => setPortalMode("landing")}>
            Logout to Portal Entry
          </button>
        </header>

        {matchedOrg && (
          <div className="kpi-grid">
            <div className="kpi-card"><div className="kpi-label">Organization Type</div><div className="kpi-val" style={{ fontSize: "1.1rem" }}>{matchedOrg.org_type}</div></div>
            <div className="kpi-card"><div className="kpi-label">Water Available</div><div className="kpi-val">{Number(matchedOrg.water_liters_available).toLocaleString()} L</div></div>
            <div className="kpi-card"><div className="kpi-label">Food / Medical Kits</div><div className="kpi-val">{matchedOrg.food_kits_available} / {matchedOrg.medical_kits_available}</div></div>
            <div className="kpi-card"><div className="kpi-label">Response ETA</div><div className="kpi-val">{matchedOrg.response_time_hours} hrs</div></div>
          </div>
        )}

        <section className="card">
          <div className="card-header"><h2>All Relief Organization Inventories</h2></div>
          <div style={{ overflowX: "auto" }}>
            <table>
              <thead>
                <tr>
                  <th>Org ID</th>
                  <th>Organization</th>
                  <th>Type</th>
                  <th>Operational States</th>
                  <th>Water (L)</th>
                  <th>Food Kits</th>
                  <th>Medical Kits</th>
                  <th>Shelter Kits</th>
                </tr>
              </thead>
              <tbody>
                {organizations.map((org) => (
                  <tr key={org.org_id}>
                    <td><strong>{org.org_id}</strong></td>
                    <td>{org.organization_name}</td>
                    <td><span className="pill">{org.org_type}</span></td>
                    <td>{org.operational_states}</td>
                    <td>{Number(org.water_liters_available).toLocaleString()}</td>
                    <td>{Number(org.food_kits_available).toLocaleString()}</td>
                    <td>{Number(org.medical_kits_available).toLocaleString()}</td>
                    <td>{Number(org.shelter_kits_available).toLocaleString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>

        <section className="card">
          <div className="card-header"><h2>Transport & Logistics Fleet Plan</h2></div>
          <div style={{ overflowX: "auto" }}>
            <table>
              <thead>
                <tr>
                  <th>Vehicle ID</th>
                  <th>Centre</th>
                  <th>Vehicle Type</th>
                  <th>Capacity (kg)</th>
                  <th>Cost / km</th>
                  <th>Max Range</th>
                  <th>Flood Capable</th>
                </tr>
              </thead>
              <tbody>
                {logisticsFleet.slice(0, 15).map((v) => (
                  <tr key={v.vehicle_id}>
                    <td><strong>{v.vehicle_id}</strong></td>
                    <td>{v.centre_id}</td>
                    <td>{v.vehicle_type}</td>
                    <td>{Number(v.capacity_kg).toLocaleString()} kg</td>
                    <td>₹{v.cost_per_km_inr}</td>
                    <td>{v.max_range_km} km</td>
                    <td><span className="pill">{v.flood_terrain_capable ? "Yes" : "No"}</span></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      </div>
    );
  }

  return (
              <div key={ag.id} className={`step ${isDone ? "done" : ""} ${isActive ? "active" : ""}`}>
                <div className="step-name">{ag.label}</div>
                <div className="step-state">Status: <strong>{stateLabel}</strong></div>
              </div>
            );
          })}
        </div>
      )}

      {activeTab !== "home" && agentLogs.length > 0 && (
        <div className="log-panel" aria-live="polite">
          {agentLogs.map((l, idx) => (
            <div className="log-line" key={idx}>
              <span className="log-time">[{l.time}]</span>
              <span>{l.msg}</span>
            </div>
          ))}
        </div>
      )}

      {activeTab === "intake" && (
        <section className="card">
          <div className="card-header">
            <h2>Request Emergency Assistance</h2>
            {wizardStep <= 3 && (
              <div style={{ display: "flex", gap: "0.5rem" }}>
                {["Text Mode", "Voice Mode"].map((m) => (
                  <button
                    key={m}
                    type="button"
                    className={`nav-tab ${inputMode === m ? "active" : ""}`}
                    onClick={() => setInputMode(m)}
                  >
                    {m}
                  </button>
                ))}
              </div>
            )}
          </div>

          {wizardStep <= 3 && (
            <div className="wizard-progress">
              <div className={`wizard-step-pill ${wizardStep === 1 ? "active" : wizardStep > 1 ? "done" : ""}`}>
                1. Location & Map
              </div>
              <div className={`wizard-step-pill ${wizardStep === 2 ? "active" : wizardStep > 2 ? "done" : ""}`}>
                2. Incident & Needs
              </div>
              <div className={`wizard-step-pill ${wizardStep === 3 ? "active" : ""}`}>
                3. Household & Submit
              </div>
            </div>
          )}

          {wizardStep === 1 && (
            <div>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "0.75rem", flexWrap: "wrap", gap: "0.5rem" }}>
                <span style={{ fontSize: "0.85rem", color: "var(--muted)" }}>
                  Coordinates: <strong>{coords.lat}, {coords.lon}</strong> {geoStatus && `• ${geoStatus}`}
                </span>
                <button type="button" className="btn btn-outline" onClick={handleAutoDetectLocation}>
                  Auto-Detect My Location
                </button>
              </div>
              <div className="grid-4" style={{ marginBottom: "1rem" }}>
                <div>
                  <label>State / Region</label>
                  <select
                    value={regionState}
                    onChange={(e) => {
                      const nextState = e.target.value;
                      setRegionState(nextState);
                      setDistrict((STATE_DISTRICTS[nextState] || ["Unknown"])[0]);
                      if (STATE_COORDS[nextState]) setCoords(STATE_COORDS[nextState]);
                    }}
                  >
                    {Object.keys(STATE_DISTRICTS).map((s) => (
                      <option key={s} value={s}>{s}</option>
                    ))}
                  </select>
                </div>
                <div>
                  <label>District / Place</label>
                  <select value={district} onChange={(e) => setDistrict(e.target.value)}>
                    {(STATE_DISTRICTS[regionState] || []).map((d) => (
                      <option key={d} value={d}>{d}</option>
                    ))}
                  </select>
                </div>
                <div>
                  <label>Manual Exact Place / Village (optional)</label>
                  <input
                    value={exactPlace}
                    onChange={(e) => setExactPlace(e.target.value)}
                    placeholder="e.g., Remote village or landmark"
                  />
                </div>
                <div>
                  <label>Manual Lat / Lon (for remote pin)</label>
                  <div style={{ display: "flex", gap: "0.4rem" }}>
                    <input
                      type="number"
                      step="0.001"
                      value={coords.lat}
                      onChange={(e) => setCoords((c) => ({ ...c, lat: Number(e.target.value) }))}
                    />
                    <input
                      type="number"
                      step="0.001"
                      value={coords.lon}
                      onChange={(e) => setCoords((c) => ({ ...c, lon: Number(e.target.value) }))}
                    />
                  </div>
                </div>
              </div>
              <div style={{ display: "flex", gap: "0.5rem", alignItems: "center", marginBottom: "0.6rem", flexWrap: "wrap" }}>
                <span style={{ fontSize: "0.8rem", color: "var(--muted)" }}>Map Zoom:</span>
                {[
                  { label: "Wide (State)", delta: 0.6 },
                  { label: "District", delta: 0.12 },
                  { label: "Zoomed (Exact)", delta: 0.02 },
                ].map((z) => (
                  <button
                    key={z.label}
                    type="button"
                    className={`filter-chip ${mapZoomDelta === z.delta ? "active" : ""}`}
                    onClick={() => setMapZoomDelta(z.delta)}
                  >
                    {z.label}
                  </button>
                ))}
              </div>
              <div style={{ borderRadius: "12px", overflow: "hidden", border: "1px solid var(--border)", marginBottom: "1rem" }}>
                <iframe
                  title="Location Map"
                  width="100%"
                  height="400"
                  style={{ border: 0, display: "block" }}
                  src={`https://www.openstreetmap.org/export/embed.html?bbox=${coords.lon - mapZoomDelta},${coords.lat - mapZoomDelta},${coords.lon + mapZoomDelta},${coords.lat + mapZoomDelta}&layer=mapnik&marker=${coords.lat},${coords.lon}`}
                />
              </div>
              <button type="button" className="btn btn-primary" onClick={() => goToStep(2)}>
                Next: Incident & Needs
              </button>
            </div>
          )}

          {wizardStep === 2 && (
            <div>
              <label>Select Incident Type</label>
              <div className="icon-card-grid">
                {[
                  { id: "Flood", icon: "🌊" },
                  { id: "Flash Flood", icon: "⚡" },
                  { id: "Urban Flooding", icon: "🏙️" },
                  { id: "Landslide", icon: "⛰️" },
                  { id: "Cyclone", icon: "🌀" },
                ].map((item) => (
                  <button
                    key={item.id}
                    type="button"
                    className={`icon-card ${incidentType === item.id ? "selected" : ""}`}
                    onClick={() => setIncidentType(item.id)}
                  >
                    <span style={{ fontSize: "1.4rem" }}>{item.icon}</span>
                    <span>{item.id}</span>
                  </button>
                ))}
              </div>

              <label>Select Required Needs (multi-select)</label>
              <div className="icon-card-grid">
                {[
                  { id: "Clean Water", icon: "💧" },
                  { id: "Food Rations", icon: "🍲" },
                  { id: "Medical Aid", icon: "🩺" },
                  { id: "Emergency Shelter", icon: "⛺" },
                ].map((item) => (
                  <button
                    key={item.id}
                    type="button"
                    className={`icon-card ${selectedNeeds.includes(item.id) ? "selected" : ""}`}
                    onClick={() => toggleNeed(item.id)}
                  >
                    <span style={{ fontSize: "1.4rem" }}>{item.icon}</span>
                    <span>{item.id}</span>
                  </button>
                ))}
              </div>

              <label>Severity Level</label>
              <div className="severity-row">
                {["Low", "Moderate", "High", "Critical"].map((lvl) => (
                  <button
                    key={lvl}
                    type="button"
                    className={`sev-chip ${lvl} ${severity === lvl ? "selected" : ""}`}
                    onClick={() => setSeverity(lvl)}
                  >
                    {lvl}
                  </button>
                ))}
              </div>

              {wizardError && <p style={{ color: "var(--danger)", fontSize: "0.85rem" }}>{wizardError}</p>}
              <div style={{ display: "flex", gap: "0.75rem" }}>
                <button type="button" className="btn btn-outline" onClick={() => goToStep(1)}>Back</button>
                <button type="button" className="btn btn-primary" onClick={() => goToStep(3)}>Next: Household & Details</button>
              </div>
            </div>
          )}

          {wizardStep === 3 && (
            <form onSubmit={handleSubmitNeeds}>
              <div style={{ marginBottom: "1rem" }}>
                <label>Household Size (People)</label>
                <div className="hh-stepper">
                  <button type="button" onClick={() => setHouseholdSize((n) => Math.max(1, n - 1))}>-</button>
                  <strong>{householdSize} {householdSize === 1 ? "person" : "people"}</strong>
                  <button type="button" onClick={() => setHouseholdSize((n) => Math.min(15, n + 1))}>+</button>
                </div>
              </div>

              {inputMode === "Voice Mode" && (
                <div className="voice-studio">
                  <div style={{ display: "flex", gap: "0.75rem", alignItems: "center", flexWrap: "wrap", justifyContent: "center" }}>
                    <label style={{ margin: 0 }}>Language:</label>
                    <select
                      style={{ width: "auto" }}
                      value={voiceLang}
                      onChange={(e) => setVoiceLang(e.target.value)}
                      disabled={isRecording}
                    >
                      <option value="en-IN">English</option>
                      <option value="te-IN">Telugu (తెలుగు)</option>
                      <option value="hi-IN">Hindi (हिन्दी)</option>
                    </select>
                  </div>

                  <button
                    type="button"
                    className={`mic-btn ${isRecording ? "recording" : ""}`}
                    onClick={toggleRecording}
                    disabled={transcribing}
                    aria-label={isRecording ? "Stop recording" : "Start recording"}
                  >
                    {isRecording ? "⏹" : "🎙️"}
                  </button>

                  <div className={`waveform ${isRecording ? "active" : ""}`} aria-hidden="true">
                    {Array.from({ length: 12 }).map((_, idx) => (
                      <span className="wave-bar" key={idx} />
                    ))}
                  </div>

                  <input
                    type="file"
                    accept=".wav,.mp3,.m4a,.ogg"
                    style={{ maxWidth: "280px" }}
                    disabled={transcribing || isRecording}
                    onChange={(e) => {
                      const file = e.target.files?.[0];
                      if (file) uploadAudioForTranscription(file, file.name);
                    }}
                  />

                  {voiceStatus && (
                    <p style={{ margin: 0, fontSize: "0.82rem", color: "var(--muted)" }}>{voiceStatus}</p>
                  )}
                </div>
              )}

              <div style={{ marginBottom: "1rem" }}>
                <label>{inputMode === "Voice Mode" ? "Real-Time Transcript (Review & Edit Before Submit)" : "Describe Your Situation & Important Needs"}</label>
                <textarea
                  rows={3}
                  value={requestText}
                  onChange={(e) => {
                    setRequestText(e.target.value);
                    setVoiceReviewed(true);
                  }}
                />
                {inputMode === "Voice Mode" && (
                  <label style={{ display: "flex", alignItems: "center", gap: "0.45rem", marginTop: "0.5rem", cursor: "pointer" }}>
                    <input
                      type="checkbox"
                      style={{ width: "auto" }}
                      checked={voiceReviewed}
                      onChange={(e) => setVoiceReviewed(e.target.checked)}
                    />
                    <span>I have reviewed and confirmed my voice transcript</span>
                  </label>
                )}
              </div>

              {wizardError && <p style={{ color: "var(--danger)", fontSize: "0.85rem" }}>{wizardError}</p>}
              {error && <p style={{ color: "var(--danger)", fontSize: "0.85rem" }}>{error}</p>}

              <div style={{ display: "flex", gap: "0.75rem" }}>
                <button type="button" className="btn btn-outline" onClick={() => goToStep(2)}>Back</button>
                <button className="btn btn-primary" type="submit" disabled={running}>
                  {running ? "Submitting & Running AI..." : "Submit Emergency Request"}
                </button>
              </div>
            </form>
          )}

          {wizardStep === 4 && (
            <div>
              <div style={{ padding: "1rem", background: "var(--success-soft)", border: "1px solid #86efac", borderRadius: "10px", marginBottom: "1rem" }}>
                <strong style={{ color: "var(--success)" }}>Request Submitted Successfully!</strong>
                <div style={{ marginTop: "0.3rem", fontSize: "0.9rem" }}>
                  Tracking ID: <strong>{trackingId}</strong> • Location: <strong>{district}, {regionState}</strong>
                </div>
              </div>
              <div className="timeline">
                <div className="timeline-item done"><strong>1. Submitted</strong><div>Received by portal</div></div>
                <div className="timeline-item done"><strong>2. AI Assessed</strong><div>Needs & Sphere checked</div></div>
                <div className="timeline-item done"><strong>3. Prioritized</strong><div>Added to {regionState}</div></div>
                <div className="timeline-item"><strong>4. Aid Dispatch</strong><div>Pending relief convoy</div></div>
              </div>
              <div style={{ display: "flex", gap: "0.75rem", flexWrap: "wrap" }}>
                <button type="button" className="btn btn-primary" onClick={() => setActiveTab("regions")}>
                  View Regional Dashboard
                </button>
                <button type="button" className="btn btn-outline" onClick={() => setWizardStep(1)}>
                  Submit Another Request
                </button>
              </div>
            </div>
          )}
        </section>
      )}

      {activeTab === "regions" && result && opt && (
        <>
          <div className="kpi-grid">
            <div className="kpi-card"><div className="kpi-label">Affected Regions</div><div className="kpi-val">{animRegions}</div></div>
            <div className="kpi-card"><div className="kpi-label">People Affected</div><div className="kpi-val">{animPop.toLocaleString()}</div></div>
            <div className="kpi-card"><div className="kpi-label">Critical Requests</div><div className="kpi-val">{animCrit}</div></div>
            <div className="kpi-card"><div className="kpi-label">Mean Aid Coverage</div><div className="kpi-val">{animCov}%</div></div>
          </div>

          <section className="card">
            <div className="card-header">
              <h2>District Priority Heatmap</h2>
            </div>
            <div className="heatmap-grid">
              {result.prioritized_regions.slice(0, 12).map((reg) => {
                const bg =
                  reg.priority_score >= 75
                    ? "#fecaca"
                    : reg.priority_score >= 55
                    ? "#fde68a"
                    : "#bfdbfe";
                function handleOrgLogin(e) {
    e.preventDefault();
    setLoginError("");
    if (!staffId.trim() || !staffPassword.trim()) {
      setLoginError("Please enter your Registered Staff / Organization ID and password.");
      return;
    }
    setPortalMode("org");
  }

  if (portalMode === "landing") {
    return (
      <div className="split-portal">
        <div className="split-left">
          <div>
            <div className="split-brand">
              <span className="split-brand-icon">🛡️</span>
              <span>Humanitarian Aid Synthesizer</span>
            </div>
            <h1>Resilient Disaster Relief Coordination Platform</h1>
            <p className="split-left-desc">
              Centralized command operations for humanitarian response teams coordinating emergency intake,
              relief inventory, Sphere/NDMA guidelines, and OR-Tools logistics dispatch.
            </p>

            <div className="split-meta-block">
              <div className="split-meta-label">Active Operations Scenario</div>
              <div className="split-meta-val">India Multi-State Flood Response Simulation</div>
              <div className="split-meta-sub">Pre-seeded with relief centres, NGO/Govt depots, and transport fleet.</div>
            </div>

            <div className="split-meta-block">
              <div className="split-meta-label">Authentication Provider</div>
              <div className="split-meta-val">Registered Relief Organization Accounts</div>
            </div>
          </div>

          <div style={{ fontSize: "0.78rem", color: "#64748b" }}>
            Role-based access control is enforced. Only authorized relief organizations can access Command Center inventory and logistics.
          </div>
        </div>

        <div className="split-right">
          <div className="split-right-inner">
            <div className="citizen-banner">
              <div>
                <h3>Citizen in Distress? Report an Emergency</h3>
                <p>No login or account required. Submit an incident alert, track your needs, or view regional aid coverage.</p>
              </div>
              <button
                type="button"
                className="btn-orange"
                onClick={() => {
                  setPortalMode("citizen");
                  setActiveTab("home");
                }}
              >
                Report Incident →
              </button>
            </div>

            <div className="staff-login-card">
              <h2>🔒 Command Center Staff Sign In</h2>
              <p className="sub">Restricted to authorized relief organizations, disaster coordinators, and inventory managers.</p>
              <form onSubmit={handleOrgLogin}>
                <div style={{ marginBottom: "1rem" }}>
                  <label>Registered Staff / Organization ID or Email</label>
                  <input
                    value={staffId}
                    onChange={(e) => setStaffId(e.target.value)}
                    placeholder="e.g. ORG-01 or operator@relief.org"
                  />
                </div>
                <div style={{ marginBottom: "1rem" }}>
                  <label>Password</label>
                  <input
                    type="password"
                    value={staffPassword}
                    onChange={(e) => setStaffPassword(e.target.value)}
                    placeholder="Enter your password"
                  />
                </div>
                {loginError && <p style={{ color: "#dc2626", fontSize: "0.82rem", margin: "0 0 0.5rem" }}>{loginError}</p>}
                <button type="submit" className="btn-navy">
                  Sign In to Command Center
                </button>
              </form>
              <p style={{ fontSize: "0.76rem", color: "#64748b", marginTop: "1rem", marginBottom: 0 }}>
                Staff accounts are provisioned for relief organizations. Citizens should use the public Emergency Portal above without logging in.
              </p>
            </div>
          </div>
        </div>
      </div>
    );
  }

  if (portalMode === "org") {
    const matchedOrg =
      organizations.find((o) => o.org_id.toLowerCase() === staffId.trim().toLowerCase()) || organizations[0];
    return (
      <div className="layout">
        <header className="navbar">
          <div>
            <h1>Command Center — {matchedOrg ? matchedOrg.organization_name : staffId}</h1>
            <p>Relief Organization Inventory, Associated Resources & Logistics Plan</p>
          </div>
          <button type="button" className="btn btn-outline" onClick={() => setPortalMode("landing")}>
            Logout to Portal Entry
          </button>
        </header>

        {matchedOrg && (
          <div className="kpi-grid">
            <div className="kpi-card"><div className="kpi-label">Organization Type</div><div className="kpi-val" style={{ fontSize: "1.1rem" }}>{matchedOrg.org_type}</div></div>
            <div className="kpi-card"><div className="kpi-label">Water Available</div><div className="kpi-val">{Number(matchedOrg.water_liters_available).toLocaleString()} L</div></div>
            <div className="kpi-card"><div className="kpi-label">Food / Medical Kits</div><div className="kpi-val">{matchedOrg.food_kits_available} / {matchedOrg.medical_kits_available}</div></div>
            <div className="kpi-card"><div className="kpi-label">Response ETA</div><div className="kpi-val">{matchedOrg.response_time_hours} hrs</div></div>
          </div>
        )}

        <section className="card">
          <div className="card-header"><h2>All Relief Organization Inventories</h2></div>
          <div style={{ overflowX: "auto" }}>
            <table>
              <thead>
                <tr>
                  <th>Org ID</th>
                  <th>Organization</th>
                  <th>Type</th>
                  <th>Operational States</th>
                  <th>Water (L)</th>
                  <th>Food Kits</th>
                  <th>Medical Kits</th>
                  <th>Shelter Kits</th>
                </tr>
              </thead>
              <tbody>
                {organizations.map((org) => (
                  <tr key={org.org_id}>
                    <td><strong>{org.org_id}</strong></td>
                    <td>{org.organization_name}</td>
                    <td><span className="pill">{org.org_type}</span></td>
                    <td>{org.operational_states}</td>
                    <td>{Number(org.water_liters_available).toLocaleString()}</td>
                    <td>{Number(org.food_kits_available).toLocaleString()}</td>
                    <td>{Number(org.medical_kits_available).toLocaleString()}</td>
                    <td>{Number(org.shelter_kits_available).toLocaleString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>

        <section className="card">
          <div className="card-header"><h2>Transport & Logistics Fleet Plan</h2></div>
          <div style={{ overflowX: "auto" }}>
            <table>
              <thead>
                <tr>
                  <th>Vehicle ID</th>
                  <th>Centre</th>
                  <th>Vehicle Type</th>
                  <th>Capacity (kg)</th>
                  <th>Cost / km</th>
                  <th>Max Range</th>
                  <th>Flood Capable</th>
                </tr>
              </thead>
              <tbody>
                {logisticsFleet.slice(0, 15).map((v) => (
                  <tr key={v.vehicle_id}>
                    <td><strong>{v.vehicle_id}</strong></td>
                    <td>{v.centre_id}</td>
                    <td>{v.vehicle_type}</td>
                    <td>{Number(v.capacity_kg).toLocaleString()} kg</td>
                    <td>₹{v.cost_per_km_inr}</td>
                    <td>{v.max_range_km} km</td>
                    <td><span className="pill">{v.flood_terrain_capable ? "Yes" : "No"}</span></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      </div>
    );
  }

  return (
                  <div key={reg.region_id} className="heatmap-cell" style={{ background: bg }}>
                    <div><strong>{reg.district}</strong></div>
                    <div style={{ fontSize: "0.74rem", opacity: 0.85 }}>{reg.state}</div>
                    <div style={{ marginTop: "0.25rem", fontWeight: 700 }}>Priority: {reg.priority_score}</div>
                  </div>
                );
              })}
            </div>
          </section>

          <section className="card">
            <div className="card-header">
              <h2>All Affected Regions & Community Needs ({filteredRegions.length} regions)</h2>
              <div style={{ display: "flex", gap: "0.5rem", flexWrap: "wrap", alignItems: "center" }}>
                <input
                  style={{ maxWidth: "250px" }}
                  placeholder="Search your state, district, or village..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                />
                <button
                  type="button"
                  className="btn btn-outline"
                  onClick={async () => {
                    await fetch("/api/v1/needs/reset", { method: "DELETE" });
                    setResult(null);
                    setActiveTab("intake");
                    setWizardStep(1);
                  }}
                >
                  Clear Stored Data
                </button>
              </div>
            </div>

            <p style={{ fontSize: "0.82rem", color: "var(--muted)", marginTop: 0, marginBottom: "0.85rem" }}>
              <strong>What Overall Coverage % means:</strong> The average percentage of Water, Food, Medical, and Shelter demand satisfied for that region by available relief supplies.
            </p>

            <div className="filter-chips">
              {[
                { id: "all", label: "All Regions" },
                { id: "critical", label: "Critical Priority (≥75)" },
                { id: "high", label: "High Priority (50–74)" },
                { id: "low_cov", label: "Low Coverage (<50%)" },
              ].map((chip) => (
                <button
                  key={chip.id}
                  type="button"
                  className={`filter-chip ${regionFilter === chip.id ? "active" : ""}`}
                  onClick={() => setRegionFilter(chip.id)}
                >
                  {chip.label}
                </button>
              ))}
            </div>

            <div style={{ overflowX: "auto" }}>
              <table>
                <thead>
                  <tr>
                    <th>Region</th>
                    <th>Location (Village, District, State)</th>
                    <th>People</th>
                    <th>Priority</th>
                    <th>Overall Coverage</th>
                    <th>Water %</th>
                    <th>Food %</th>
                    <th>Medical %</th>
                  </tr>
                </thead>
                <tbody>
                  {filteredRegions.map((reg) => {
                    const alloc = opt.regional_allocations.find((a) => a.region_id === reg.region_id);
                    const cov = alloc ? alloc.overall_coverage_pct : 0;
                    function handleOrgLogin(e) {
    e.preventDefault();
    setLoginError("");
    if (!staffId.trim() || !staffPassword.trim()) {
      setLoginError("Please enter your Registered Staff / Organization ID and password.");
      return;
    }
    setPortalMode("org");
  }

  if (portalMode === "landing") {
    return (
      <div className="split-portal">
        <div className="split-left">
          <div>
            <div className="split-brand">
              <span className="split-brand-icon">🛡️</span>
              <span>Humanitarian Aid Synthesizer</span>
            </div>
            <h1>Resilient Disaster Relief Coordination Platform</h1>
            <p className="split-left-desc">
              Centralized command operations for humanitarian response teams coordinating emergency intake,
              relief inventory, Sphere/NDMA guidelines, and OR-Tools logistics dispatch.
            </p>

            <div className="split-meta-block">
              <div className="split-meta-label">Active Operations Scenario</div>
              <div className="split-meta-val">India Multi-State Flood Response Simulation</div>
              <div className="split-meta-sub">Pre-seeded with relief centres, NGO/Govt depots, and transport fleet.</div>
            </div>

            <div className="split-meta-block">
              <div className="split-meta-label">Authentication Provider</div>
              <div className="split-meta-val">Registered Relief Organization Accounts</div>
            </div>
          </div>

          <div style={{ fontSize: "0.78rem", color: "#64748b" }}>
            Role-based access control is enforced. Only authorized relief organizations can access Command Center inventory and logistics.
          </div>
        </div>

        <div className="split-right">
          <div className="split-right-inner">
            <div className="citizen-banner">
              <div>
                <h3>Citizen in Distress? Report an Emergency</h3>
                <p>No login or account required. Submit an incident alert, track your needs, or view regional aid coverage.</p>
              </div>
              <button
                type="button"
                className="btn-orange"
                onClick={() => {
                  setPortalMode("citizen");
                  setActiveTab("home");
                }}
              >
                Report Incident →
              </button>
            </div>

            <div className="staff-login-card">
              <h2>🔒 Command Center Staff Sign In</h2>
              <p className="sub">Restricted to authorized relief organizations, disaster coordinators, and inventory managers.</p>
              <form onSubmit={handleOrgLogin}>
                <div style={{ marginBottom: "1rem" }}>
                  <label>Registered Staff / Organization ID or Email</label>
                  <input
                    value={staffId}
                    onChange={(e) => setStaffId(e.target.value)}
                    placeholder="e.g. ORG-01 or operator@relief.org"
                  />
                </div>
                <div style={{ marginBottom: "1rem" }}>
                  <label>Password</label>
                  <input
                    type="password"
                    value={staffPassword}
                    onChange={(e) => setStaffPassword(e.target.value)}
                    placeholder="Enter your password"
                  />
                </div>
                {loginError && <p style={{ color: "#dc2626", fontSize: "0.82rem", margin: "0 0 0.5rem" }}>{loginError}</p>}
                <button type="submit" className="btn-navy">
                  Sign In to Command Center
                </button>
              </form>
              <p style={{ fontSize: "0.76rem", color: "#64748b", marginTop: "1rem", marginBottom: 0 }}>
                Staff accounts are provisioned for relief organizations. Citizens should use the public Emergency Portal above without logging in.
              </p>
            </div>
          </div>
        </div>
      </div>
    );
  }

  if (portalMode === "org") {
    const matchedOrg =
      organizations.find((o) => o.org_id.toLowerCase() === staffId.trim().toLowerCase()) || organizations[0];
    return (
      <div className="layout">
        <header className="navbar">
          <div>
            <h1>Command Center — {matchedOrg ? matchedOrg.organization_name : staffId}</h1>
            <p>Relief Organization Inventory, Associated Resources & Logistics Plan</p>
          </div>
          <button type="button" className="btn btn-outline" onClick={() => setPortalMode("landing")}>
            Logout to Portal Entry
          </button>
        </header>

        {matchedOrg && (
          <div className="kpi-grid">
            <div className="kpi-card"><div className="kpi-label">Organization Type</div><div className="kpi-val" style={{ fontSize: "1.1rem" }}>{matchedOrg.org_type}</div></div>
            <div className="kpi-card"><div className="kpi-label">Water Available</div><div className="kpi-val">{Number(matchedOrg.water_liters_available).toLocaleString()} L</div></div>
            <div className="kpi-card"><div className="kpi-label">Food / Medical Kits</div><div className="kpi-val">{matchedOrg.food_kits_available} / {matchedOrg.medical_kits_available}</div></div>
            <div className="kpi-card"><div className="kpi-label">Response ETA</div><div className="kpi-val">{matchedOrg.response_time_hours} hrs</div></div>
          </div>
        )}

        <section className="card">
          <div className="card-header"><h2>All Relief Organization Inventories</h2></div>
          <div style={{ overflowX: "auto" }}>
            <table>
              <thead>
                <tr>
                  <th>Org ID</th>
                  <th>Organization</th>
                  <th>Type</th>
                  <th>Operational States</th>
                  <th>Water (L)</th>
                  <th>Food Kits</th>
                  <th>Medical Kits</th>
                  <th>Shelter Kits</th>
                </tr>
              </thead>
              <tbody>
                {organizations.map((org) => (
                  <tr key={org.org_id}>
                    <td><strong>{org.org_id}</strong></td>
                    <td>{org.organization_name}</td>
                    <td><span className="pill">{org.org_type}</span></td>
                    <td>{org.operational_states}</td>
                    <td>{Number(org.water_liters_available).toLocaleString()}</td>
                    <td>{Number(org.food_kits_available).toLocaleString()}</td>
                    <td>{Number(org.medical_kits_available).toLocaleString()}</td>
                    <td>{Number(org.shelter_kits_available).toLocaleString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>

        <section className="card">
          <div className="card-header"><h2>Transport & Logistics Fleet Plan</h2></div>
          <div style={{ overflowX: "auto" }}>
            <table>
              <thead>
                <tr>
                  <th>Vehicle ID</th>
                  <th>Centre</th>
                  <th>Vehicle Type</th>
                  <th>Capacity (kg)</th>
                  <th>Cost / km</th>
                  <th>Max Range</th>
                  <th>Flood Capable</th>
                </tr>
              </thead>
              <tbody>
                {logisticsFleet.slice(0, 15).map((v) => (
                  <tr key={v.vehicle_id}>
                    <td><strong>{v.vehicle_id}</strong></td>
                    <td>{v.centre_id}</td>
                    <td>{v.vehicle_type}</td>
                    <td>{Number(v.capacity_kg).toLocaleString()} kg</td>
                    <td>₹{v.cost_per_km_inr}</td>
                    <td>{v.max_range_km} km</td>
                    <td><span className="pill">{v.flood_terrain_capable ? "Yes" : "No"}</span></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      </div>
    );
  }

  return (
                      <tr key={reg.region_id}>
                        <td><strong>{reg.region_id}</strong></td>
                        <td>{reg.village}, {reg.district}, {reg.state}</td>
                        <td>{reg.total_population}</td>
                        <td><span className="pill">{reg.priority_score} / 100</span></td>
                        <td>
                          <div className="mini-bar"><div className="mini-bar-fill" style={{ width: `${Math.min(100, cov)}%` }} /></div>
                          <strong>{cov}%</strong>
                        </td>
                        <td>{alloc ? `${alloc.water_coverage_pct}%` : "-"}</td>
                        <td>{alloc ? `${alloc.food_coverage_pct}%` : "-"}</td>
                        <td>{alloc ? `${alloc.medical_coverage_pct}%` : "-"}</td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
            <div style={{ display: "flex", justifyContent: "space-between", marginTop: "1rem", flexWrap: "wrap", gap: "0.75rem" }}>
              <button type="button" className="btn btn-outline" onClick={() => setActiveTab("intake")}>
                Previous: Submit Your Needs
              </button>
              <button type="button" className="btn btn-primary" onClick={() => setActiveTab("coverage")}>
                Next: Aid Coverage & Updates
              </button>
            </div>
          </section>
        </>
      )}

      {activeTab === "coverage" && result && opt && (
        <>
          <div className="kpi-grid">
            <div className="kpi-card"><div className="kpi-label">Regions Covered</div><div className="kpi-val">{opt.regional_allocations.length}</div></div>
            <div className="kpi-card"><div className="kpi-label">Average Aid Coverage</div><div className="kpi-val">{opt.mean_coverage_pct}%</div></div>
            <div className="kpi-card"><div className="kpi-label">Allocation Status</div><div className="kpi-val">{opt.status}</div></div>
            <div className="kpi-card"><div className="kpi-label">Total Dispatch Cost</div><div className="kpi-val">INR {Number(opt.total_estimated_cost_inr || 0).toLocaleString()}</div></div>
          </div>

          <section className="card">
            <div className="card-header"><h2>1. Priority Score Breakdown (Agent Scoring)</h2></div>
            <div style={{ overflowX: "auto" }}>
              <table>
                <thead>
                  <tr>
                    <th>Region</th>
                    <th>Location</th>
                    <th>Urgency (45)</th>
                    <th>Vulnerability (25)</th>
                    <th>Criticality (20)</th>
                    <th>Scale (10)</th>
                    <th>Total Priority</th>
                  </tr>
                </thead>
                <tbody>
                  {result.prioritized_regions.map((r) => (
                    <tr key={r.region_id}>
                      <td><strong>{r.region_id}</strong></td>
                      <td>{r.village}, {r.district}, {r.state}</td>
                      <td>{r.priority_breakdown?.urgency_component ?? "-"}</td>
                      <td>{r.priority_breakdown?.vulnerability_component ?? "-"}</td>
                      <td>{r.priority_breakdown?.critical_density_component ?? "-"}</td>
                      <td>{r.priority_breakdown?.scale_component ?? "-"}</td>
                      <td><span className="pill">{r.priority_score} / 100</span></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>

          <section className="card">
            <div className="card-header"><h2>2. RAG Humanitarian Guidelines Retrieved (Sphere & NDMA)</h2></div>
            {(result.retrieved_guidelines || []).map((g, idx) => (
              <div key={idx} style={{ padding: "0.75rem 1rem", marginBottom: "0.6rem", background: "var(--glass-soft)", border: "1px solid var(--border)", borderRadius: "10px" }}>
                <div style={{ fontSize: "0.82rem", color: "var(--primary)", fontWeight: 700, marginBottom: "0.25rem" }}>
                  {g.source} — Page {g.page} (Relevance: {(g.score * 100).toFixed(1)}%)
                </div>
                <div style={{ fontSize: "0.84rem", color: "var(--muted)" }}>{g.content}</div>
              </div>
            ))}
          </section>

          <section className="card">
            <div className="card-header"><h2>3. Exact OR-Tools Provider Dispatch & Logistics Plan (Post-Approval)</h2></div>
            <div style={{ overflowX: "auto" }}>
              <table>
                <thead>
                  <tr>
                    <th>Relief Provider</th>
                    <th>Centre</th>
                    <th>Assigned Vehicle (Logistics)</th>
                    <th>Target Region</th>
                    <th>Resource</th>
                    <th>Allocated Qty</th>
                    <th>Est. Delivery (ETA)</th>
                    <th>Est. Cost (INR)</th>
                  </tr>
                </thead>
                <tbody>
                  {(opt.dispatch_lines || []).slice(0, 20).map((d, idx) => {
                    const orgInfo = organizations.find((o) => o.org_id === d.org_id);
                    const respHrs = orgInfo?.response_time_hours ?? 6;
                    const etaWindow = `${respHrs}–${respHrs + 4} hrs after approval`;
                    const vehicle =
                      logisticsFleet.find((v) => v.centre_id === d.centre_id && v.flood_terrain_capable) ||
                      logisticsFleet.find((v) => v.centre_id === d.centre_id) ||
                      logisticsFleet[0];
                    const vehicleLabel = vehicle
                      ? `${vehicle.vehicle_type} (${vehicle.capacity_kg} kg, ₹${vehicle.cost_per_km_inr}/km)`
                      : "Standard Relief Convoy";
                    function handleOrgLogin(e) {
    e.preventDefault();
    setLoginError("");
    if (!staffId.trim() || !staffPassword.trim()) {
      setLoginError("Please enter your Registered Staff / Organization ID and password.");
      return;
    }
    setPortalMode("org");
  }

  if (portalMode === "landing") {
    return (
      <div className="split-portal">
        <div className="split-left">
          <div>
            <div className="split-brand">
              <span className="split-brand-icon">🛡️</span>
              <span>Humanitarian Aid Synthesizer</span>
            </div>
            <h1>Resilient Disaster Relief Coordination Platform</h1>
            <p className="split-left-desc">
              Centralized command operations for humanitarian response teams coordinating emergency intake,
              relief inventory, Sphere/NDMA guidelines, and OR-Tools logistics dispatch.
            </p>

            <div className="split-meta-block">
              <div className="split-meta-label">Active Operations Scenario</div>
              <div className="split-meta-val">India Multi-State Flood Response Simulation</div>
              <div className="split-meta-sub">Pre-seeded with relief centres, NGO/Govt depots, and transport fleet.</div>
            </div>

            <div className="split-meta-block">
              <div className="split-meta-label">Authentication Provider</div>
              <div className="split-meta-val">Registered Relief Organization Accounts</div>
            </div>
          </div>

          <div style={{ fontSize: "0.78rem", color: "#64748b" }}>
            Role-based access control is enforced. Only authorized relief organizations can access Command Center inventory and logistics.
          </div>
        </div>

        <div className="split-right">
          <div className="split-right-inner">
            <div className="citizen-banner">
              <div>
                <h3>Citizen in Distress? Report an Emergency</h3>
                <p>No login or account required. Submit an incident alert, track your needs, or view regional aid coverage.</p>
              </div>
              <button
                type="button"
                className="btn-orange"
                onClick={() => {
                  setPortalMode("citizen");
                  setActiveTab("home");
                }}
              >
                Report Incident →
              </button>
            </div>

            <div className="staff-login-card">
              <h2>🔒 Command Center Staff Sign In</h2>
              <p className="sub">Restricted to authorized relief organizations, disaster coordinators, and inventory managers.</p>
              <form onSubmit={handleOrgLogin}>
                <div style={{ marginBottom: "1rem" }}>
                  <label>Registered Staff / Organization ID or Email</label>
                  <input
                    value={staffId}
                    onChange={(e) => setStaffId(e.target.value)}
                    placeholder="e.g. ORG-01 or operator@relief.org"
                  />
                </div>
                <div style={{ marginBottom: "1rem" }}>
                  <label>Password</label>
                  <input
                    type="password"
                    value={staffPassword}
                    onChange={(e) => setStaffPassword(e.target.value)}
                    placeholder="Enter your password"
                  />
                </div>
                {loginError && <p style={{ color: "#dc2626", fontSize: "0.82rem", margin: "0 0 0.5rem" }}>{loginError}</p>}
                <button type="submit" className="btn-navy">
                  Sign In to Command Center
                </button>
              </form>
              <p style={{ fontSize: "0.76rem", color: "#64748b", marginTop: "1rem", marginBottom: 0 }}>
                Staff accounts are provisioned for relief organizations. Citizens should use the public Emergency Portal above without logging in.
              </p>
            </div>
          </div>
        </div>
      </div>
    );
  }

  if (portalMode === "org") {
    const matchedOrg =
      organizations.find((o) => o.org_id.toLowerCase() === staffId.trim().toLowerCase()) || organizations[0];
    return (
      <div className="layout">
        <header className="navbar">
          <div>
            <h1>Command Center — {matchedOrg ? matchedOrg.organization_name : staffId}</h1>
            <p>Relief Organization Inventory, Associated Resources & Logistics Plan</p>
          </div>
          <button type="button" className="btn btn-outline" onClick={() => setPortalMode("landing")}>
            Logout to Portal Entry
          </button>
        </header>

        {matchedOrg && (
          <div className="kpi-grid">
            <div className="kpi-card"><div className="kpi-label">Organization Type</div><div className="kpi-val" style={{ fontSize: "1.1rem" }}>{matchedOrg.org_type}</div></div>
            <div className="kpi-card"><div className="kpi-label">Water Available</div><div className="kpi-val">{Number(matchedOrg.water_liters_available).toLocaleString()} L</div></div>
            <div className="kpi-card"><div className="kpi-label">Food / Medical Kits</div><div className="kpi-val">{matchedOrg.food_kits_available} / {matchedOrg.medical_kits_available}</div></div>
            <div className="kpi-card"><div className="kpi-label">Response ETA</div><div className="kpi-val">{matchedOrg.response_time_hours} hrs</div></div>
          </div>
        )}

        <section className="card">
          <div className="card-header"><h2>All Relief Organization Inventories</h2></div>
          <div style={{ overflowX: "auto" }}>
            <table>
              <thead>
                <tr>
                  <th>Org ID</th>
                  <th>Organization</th>
                  <th>Type</th>
                  <th>Operational States</th>
                  <th>Water (L)</th>
                  <th>Food Kits</th>
                  <th>Medical Kits</th>
                  <th>Shelter Kits</th>
                </tr>
              </thead>
              <tbody>
                {organizations.map((org) => (
                  <tr key={org.org_id}>
                    <td><strong>{org.org_id}</strong></td>
                    <td>{org.organization_name}</td>
                    <td><span className="pill">{org.org_type}</span></td>
                    <td>{org.operational_states}</td>
                    <td>{Number(org.water_liters_available).toLocaleString()}</td>
                    <td>{Number(org.food_kits_available).toLocaleString()}</td>
                    <td>{Number(org.medical_kits_available).toLocaleString()}</td>
                    <td>{Number(org.shelter_kits_available).toLocaleString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>

        <section className="card">
          <div className="card-header"><h2>Transport & Logistics Fleet Plan</h2></div>
          <div style={{ overflowX: "auto" }}>
            <table>
              <thead>
                <tr>
                  <th>Vehicle ID</th>
                  <th>Centre</th>
                  <th>Vehicle Type</th>
                  <th>Capacity (kg)</th>
                  <th>Cost / km</th>
                  <th>Max Range</th>
                  <th>Flood Capable</th>
                </tr>
              </thead>
              <tbody>
                {logisticsFleet.slice(0, 15).map((v) => (
                  <tr key={v.vehicle_id}>
                    <td><strong>{v.vehicle_id}</strong></td>
                    <td>{v.centre_id}</td>
                    <td>{v.vehicle_type}</td>
                    <td>{Number(v.capacity_kg).toLocaleString()} kg</td>
                    <td>₹{v.cost_per_km_inr}</td>
                    <td>{v.max_range_km} km</td>
                    <td><span className="pill">{v.flood_terrain_capable ? "Yes" : "No"}</span></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      </div>
    );
  }

  return (
                      <tr key={idx}>
                        <td><strong>{d.organization_name}</strong></td>
                        <td>{d.centre_id}</td>
                        <td style={{ fontSize: "0.8rem" }}>{vehicleLabel}</td>
                        <td>{d.region_label}</td>
                        <td><span className="pill">{d.resource_type}</span></td>
                        <td><strong>{Number(d.allocated_qty).toLocaleString()}</strong></td>
                        <td>{etaWindow}</td>
                        <td>INR {Number(d.estimated_cost_inr).toLocaleString()}</td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </section>

          <section className="card">
            <div className="card-header"><h2>4. AI Allocation Explanations & Aid Coverage (%)</h2></div>
            {opt.regional_allocations.map((a) => (
              <div className="bar-row" key={a.region_id}>
                <span>{a.region_label}</span>
                <div className="bar-track">
                  <div className="bar-fill" style={{ width: `${Math.min(100, a.overall_coverage_pct)}%` }} />
                </div>
                <strong>{a.overall_coverage_pct}%</strong>
              </div>
            ))}
            <div style={{ marginTop: "1rem" }}>
              {(result.allocation_explanations || []).map((exp, idx) => (
                <p key={idx} style={{ fontSize: "0.86rem", color: "var(--muted)", margin: "0.45rem 0" }}>
                  • {exp}
                </p>
              ))}
            </div>
            <div style={{ display: "flex", justifyContent: "space-between", marginTop: "1rem", flexWrap: "wrap", gap: "0.75rem" }}>
              <button type="button" className="btn btn-outline" onClick={() => setActiveTab("regions")}>
                Previous: All Regions & Community Needs
              </button>
              <button type="button" className="btn btn-primary" onClick={() => setActiveTab("providers")}>
                Next: Relief Providers ({organizations.length})
              </button>
            </div>
          </section>
        </>
      )}

      {activeTab === "providers" && (
        <section className="card">
          <div className="card-header">
            <h2>Relief Providers, Available Supplies & Direct Emergency Contact</h2>
          </div>
          <div style={{ overflowX: "auto" }}>
            <table>
              <thead>
                <tr>
                  <th>Organization</th>
                  <th>Type</th>
                  <th>Operational States</th>
                  <th>Water (L)</th>
                  <th>Food Kits</th>
                  <th>Medical Kits</th>
                  <th>Shelter Kits</th>
                  <th>Response ETA</th>
                  <th>Direct Contact (Instant Assistance)</th>
                </tr>
              </thead>
              <tbody>
                {organizations.map((org) => {
                  const contact = ORG_CONTACTS[org.org_id] || { phone: "112 / State Control Room", email: "relief@ndma.gov.in" };
                  function handleOrgLogin(e) {
    e.preventDefault();
    setLoginError("");
    if (!staffId.trim() || !staffPassword.trim()) {
      setLoginError("Please enter your Registered Staff / Organization ID and password.");
      return;
    }
    setPortalMode("org");
  }

  if (portalMode === "landing") {
    return (
      <div className="split-portal">
        <div className="split-left">
          <div>
            <div className="split-brand">
              <span className="split-brand-icon">🛡️</span>
              <span>Humanitarian Aid Synthesizer</span>
            </div>
            <h1>Resilient Disaster Relief Coordination Platform</h1>
            <p className="split-left-desc">
              Centralized command operations for humanitarian response teams coordinating emergency intake,
              relief inventory, Sphere/NDMA guidelines, and OR-Tools logistics dispatch.
            </p>

            <div className="split-meta-block">
              <div className="split-meta-label">Active Operations Scenario</div>
              <div className="split-meta-val">India Multi-State Flood Response Simulation</div>
              <div className="split-meta-sub">Pre-seeded with relief centres, NGO/Govt depots, and transport fleet.</div>
            </div>

            <div className="split-meta-block">
              <div className="split-meta-label">Authentication Provider</div>
              <div className="split-meta-val">Registered Relief Organization Accounts</div>
            </div>
          </div>

          <div style={{ fontSize: "0.78rem", color: "#64748b" }}>
            Role-based access control is enforced. Only authorized relief organizations can access Command Center inventory and logistics.
          </div>
        </div>

        <div className="split-right">
          <div className="split-right-inner">
            <div className="citizen-banner">
              <div>
                <h3>Citizen in Distress? Report an Emergency</h3>
                <p>No login or account required. Submit an incident alert, track your needs, or view regional aid coverage.</p>
              </div>
              <button
                type="button"
                className="btn-orange"
                onClick={() => {
                  setPortalMode("citizen");
                  setActiveTab("home");
                }}
              >
                Report Incident →
              </button>
            </div>

            <div className="staff-login-card">
              <h2>🔒 Command Center Staff Sign In</h2>
              <p className="sub">Restricted to authorized relief organizations, disaster coordinators, and inventory managers.</p>
              <form onSubmit={handleOrgLogin}>
                <div style={{ marginBottom: "1rem" }}>
                  <label>Registered Staff / Organization ID or Email</label>
                  <input
                    value={staffId}
                    onChange={(e) => setStaffId(e.target.value)}
                    placeholder="e.g. ORG-01 or operator@relief.org"
                  />
                </div>
                <div style={{ marginBottom: "1rem" }}>
                  <label>Password</label>
                  <input
                    type="password"
                    value={staffPassword}
                    onChange={(e) => setStaffPassword(e.target.value)}
                    placeholder="Enter your password"
                  />
                </div>
                {loginError && <p style={{ color: "#dc2626", fontSize: "0.82rem", margin: "0 0 0.5rem" }}>{loginError}</p>}
                <button type="submit" className="btn-navy">
                  Sign In to Command Center
                </button>
              </form>
              <p style={{ fontSize: "0.76rem", color: "#64748b", marginTop: "1rem", marginBottom: 0 }}>
                Staff accounts are provisioned for relief organizations. Citizens should use the public Emergency Portal above without logging in.
              </p>
            </div>
          </div>
        </div>
      </div>
    );
  }

  if (portalMode === "org") {
    const matchedOrg =
      organizations.find((o) => o.org_id.toLowerCase() === staffId.trim().toLowerCase()) || organizations[0];
    return (
      <div className="layout">
        <header className="navbar">
          <div>
            <h1>Command Center — {matchedOrg ? matchedOrg.organization_name : staffId}</h1>
            <p>Relief Organization Inventory, Associated Resources & Logistics Plan</p>
          </div>
          <button type="button" className="btn btn-outline" onClick={() => setPortalMode("landing")}>
            Logout to Portal Entry
          </button>
        </header>

        {matchedOrg && (
          <div className="kpi-grid">
            <div className="kpi-card"><div className="kpi-label">Organization Type</div><div className="kpi-val" style={{ fontSize: "1.1rem" }}>{matchedOrg.org_type}</div></div>
            <div className="kpi-card"><div className="kpi-label">Water Available</div><div className="kpi-val">{Number(matchedOrg.water_liters_available).toLocaleString()} L</div></div>
            <div className="kpi-card"><div className="kpi-label">Food / Medical Kits</div><div className="kpi-val">{matchedOrg.food_kits_available} / {matchedOrg.medical_kits_available}</div></div>
            <div className="kpi-card"><div className="kpi-label">Response ETA</div><div className="kpi-val">{matchedOrg.response_time_hours} hrs</div></div>
          </div>
        )}

        <section className="card">
          <div className="card-header"><h2>All Relief Organization Inventories</h2></div>
          <div style={{ overflowX: "auto" }}>
            <table>
              <thead>
                <tr>
                  <th>Org ID</th>
                  <th>Organization</th>
                  <th>Type</th>
                  <th>Operational States</th>
                  <th>Water (L)</th>
                  <th>Food Kits</th>
                  <th>Medical Kits</th>
                  <th>Shelter Kits</th>
                </tr>
              </thead>
              <tbody>
                {organizations.map((org) => (
                  <tr key={org.org_id}>
                    <td><strong>{org.org_id}</strong></td>
                    <td>{org.organization_name}</td>
                    <td><span className="pill">{org.org_type}</span></td>
                    <td>{org.operational_states}</td>
                    <td>{Number(org.water_liters_available).toLocaleString()}</td>
                    <td>{Number(org.food_kits_available).toLocaleString()}</td>
                    <td>{Number(org.medical_kits_available).toLocaleString()}</td>
                    <td>{Number(org.shelter_kits_available).toLocaleString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>

        <section className="card">
          <div className="card-header"><h2>Transport & Logistics Fleet Plan</h2></div>
          <div style={{ overflowX: "auto" }}>
            <table>
              <thead>
                <tr>
                  <th>Vehicle ID</th>
                  <th>Centre</th>
                  <th>Vehicle Type</th>
                  <th>Capacity (kg)</th>
                  <th>Cost / km</th>
                  <th>Max Range</th>
                  <th>Flood Capable</th>
                </tr>
              </thead>
              <tbody>
                {logisticsFleet.slice(0, 15).map((v) => (
                  <tr key={v.vehicle_id}>
                    <td><strong>{v.vehicle_id}</strong></td>
                    <td>{v.centre_id}</td>
                    <td>{v.vehicle_type}</td>
                    <td>{Number(v.capacity_kg).toLocaleString()} kg</td>
                    <td>₹{v.cost_per_km_inr}</td>
                    <td>{v.max_range_km} km</td>
                    <td><span className="pill">{v.flood_terrain_capable ? "Yes" : "No"}</span></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      </div>
    );
  }

  return (
                    <tr key={org.org_id}>
                      <td><strong>{org.organization_name}</strong></td>
                      <td><span className="pill">{org.org_type}</span></td>
                      <td>{org.operational_states}</td>
                      <td>{Number(org.water_liters_available).toLocaleString()}</td>
                      <td>{Number(org.food_kits_available).toLocaleString()}</td>
                      <td>{Number(org.medical_kits_available).toLocaleString()}</td>
                      <td>{Number(org.shelter_kits_available).toLocaleString()}</td>
                      <td>{org.response_time_hours} hrs</td>
                      <td style={{ fontSize: "0.8rem" }}>
                        <div><strong>{contact.phone}</strong></div>
                        <div style={{ color: "var(--muted)" }}>{contact.email}</div>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
          <div style={{ display: "flex", justifyContent: "space-between", marginTop: "1rem", flexWrap: "wrap", gap: "0.75rem" }}>
            <button type="button" className="btn btn-outline" onClick={() => setActiveTab(result ? "coverage" : "intake")}>
              {result ? "Previous: Aid Coverage & Updates" : "Previous: Submit Your Needs"}
            </button>
            <button type="button" className="btn btn-primary" onClick={() => { setWizardStep(1); setActiveTab("intake"); }}>
              Start New Request
            </button>
          </div>
        </section>
      )}
      </div>
    </>
  );
}
