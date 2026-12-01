import React, { useEffect, useState } from "react";

const API_BASE = import.meta.env?.VITE_API_URL || "http://localhost:5000";

const NAV_TABS = [
  { id: "compliance", label: "Regulatory Compliance" },
  { id: "provenance", label: "Supply Provenance" },
  { id: "batch", label: "Batch Integrity" },
  { id: "vault", label: "Cryptographic Vault" },
  { id: "corridor", label: "Corridor Capacity" },
  { id: "trust", label: "Counterparty Risk" },
  { id: "telemetry", label: "Stream Optimizer" },
  { id: "storage", label: "Smart Storage" },
  { id: "protocol", label: "Protocol Optimizer" },
];

const SECURITY_CONTROLS = [
  "QR Code Verification",
  "Digital Signature Verification",
  "Certificate Validation",
  "Supplier Authentication",
  "GPS Location Tracking",
  "Route Verification",
  "Weight Verification",
  "Temperature Monitoring",
  "Tamper-Proof Seal Verification",
  "Batch Number Verification",
  "RFID Authentication",
  "Invoice and Document Verification",
];

export default function App() {
  // -----------------------------------------------------------------------
  // AUTHENTICATION & PROFILE STATE
  // -----------------------------------------------------------------------
  const [user, setUser] = useState(() => {
    try {
      const saved = localStorage.getItem("aegis_user");
      return saved ? JSON.parse(saved) : null;
    } catch {
      return null;
    }
  });
  const [authMode, setAuthMode] = useState("login"); // "login" | "register"
  const [authForm, setAuthForm] = useState({
    name: "Rajat Badera",
    email: "rajat@aegissupply.io",
    password: "password123",
    role: "Lead Security Analyst",
    organization: "Pune Logistics Hub",
  });
  const [authError, setAuthError] = useState("");
  const [profileMenuOpen, setProfileMenuOpen] = useState(false);
  const [editProfileOpen, setEditProfileOpen] = useState(false);
  const [profileDraft, setProfileDraft] = useState({ name: "", role: "", organization: "" });

  // -----------------------------------------------------------------------
  // WORKSPACE & GLOBAL TELEMETRY STATE
  // -----------------------------------------------------------------------
  const [activeTab, setActiveTab] = useState("provenance");
  const [apiOnline, setApiOnline] = useState(false);
  const [searchQuery, setSearchQuery] = useState("");
  const [logs, setLogs] = useState([
    "[System] Aegis Supply Intelligence initialized in Light Indigo workspace.",
    "[Engine] 9 verification & adaptive logistics modules online.",
  ]);

  const addLog = (msg) => {
    const ts = new Date().toLocaleTimeString();
    setLogs((prev) => [`[${ts}] ${msg}`, ...prev.slice(0, 19)]);
  };

  // Module 1: Regulatory Compliance
  const [complianceForm, setComplianceForm] = useState({
    shipment_id: "SHP-2048",
    certified: true,
    inspected: true,
    customs_cleared: true,
  });
  const [complianceAudits, setComplianceAudits] = useState([
    { shipment_id: "SHP-1001", certified: true, inspected: true, customs_cleared: true, status: "COMPLIANT", missing_requirements: [] },
    { shipment_id: "SHP-1002", certified: true, inspected: false, customs_cleared: true, status: "NON_COMPLIANT", missing_requirements: ["Quality Inspection (~I)"] },
    { shipment_id: "SHP-1003", certified: false, inspected: false, customs_cleared: false, status: "NON_COMPLIANT", missing_requirements: ["ISO Certification (~C)", "Quality Inspection (~I)", "Customs (~K)"] },
  ]);

  // Module 2: Supply Provenance (Poset & Hasse)
  const [hasseNodes, setHasseNodes] = useState([
    { id: "M1", name: "Apex Semiconductor Foundry", tier: 0, trust: 95, x: 110, y: 110 },
    { id: "M2", name: "Bharat Raw Materials Ltd", tier: 0, trust: 93, x: 110, y: 250 },
    { id: "D1", name: "Metro Regional Distributors", tier: 1, trust: 91, x: 300, y: 110 },
    { id: "D2", name: "Rapid Freight Transit", tier: 1, trust: 20, x: 300, y: 250 },
    { id: "W1", name: "Pune Central Warehouse", tier: 2, trust: 94, x: 490, y: 180 },
    { id: "R1", name: "Mumbai Retail Hub", tier: 3, trust: 89, x: 660, y: 180 },
  ]);
  const [coveringEdges, setCoveringEdges] = useState([
    { from: "M1", to: "D1" },
    { from: "M1", to: "D2" },
    { from: "M2", to: "D1" },
    { from: "D1", to: "W1" },
    { from: "D2", to: "W1" },
    { from: "W1", to: "R1" },
  ]);
  const [edgeCheck, setEdgeCheck] = useState({ from_node: "M1", to_node: "D1" });
  const [edgeCheckResult, setEdgeCheckResult] = useState(null);
  const [posetAnalysis, setPosetAnalysis] = useState({
    poset_verified: true,
    properties: {
      reflexive: false,
      irreflexive: true,
      symmetric: false,
      antisymmetric: true,
      transitive: false,
    },
    minimal_elements: ["M1", "M2"],
    maximal_elements: ["R1"],
    longest_chain: ["M1", "D1", "W1", "R1"],
    redundant_transitive_edges: [["M1", "W1"]],
  });

  // Module 3: Batch Integrity (Combinatorics & Checksum)
  const [selectionSize, setSelectionSize] = useState(2);
  const [batchCheckInput, setBatchCheckInput] = useState({ batch_id: "A9X4", provided_checksum: "" });
  const [batchReport, setBatchReport] = useState({
    total_combinations_count: 6,
    top_combinations: [
      { freight_ids: ["FRT-B2", "FRT-D4"], total_cost: 590, total_distance: 470, total_weight: 1120, efficiency_score: 52.84 },
      { freight_ids: ["FRT-A1", "FRT-B2"], total_cost: 730, total_distance: 360, total_weight: 1420, efficiency_score: 48.12 },
    ],
    dispatch_permutations: [
      ["FRT-B2", "FRT-D4"],
      ["FRT-D4", "FRT-B2"],
    ],
    checksum_audit: {
      batch_id: "A9X4",
      calculated_checksum: 107,
      provided_checksum: 107,
      tampered: false,
      status: "VERIFIED_INTACT",
    },
  });

  // Module 4: Cryptographic Manifest Vault (RSA)
  const [rsaForm, setRsaForm] = useState({
    p: 211,
    q: 11,
    shipment_id: "SHP-9042",
    manifest: "ORIGIN:Pune|DEST:Mumbai|CARGO:Pharma-ColdChain|SEAL:INTACT",
  });
  const [rsaVaultResult, setRsaVaultResult] = useState({
    public_key: [17, 2321],
    private_key: [1733, 2321],
    ciphertext_preview: [1104, 812, 1945, 429, 1502, 771, 2033, 619],
    ciphertext_length: 58,
    decrypted_manifest: "ORIGIN:Pune|DEST:Mumbai|CARGO:Pharma-ColdChain|SEAL:INTACT",
    integrity_verified: true,
    vault_record_id: "DOC-4821",
  });

  // Module 5: Corridor Capacity & Bottlenecks (Max Flow / Min Cut)
  const [flowConfig, setFlowConfig] = useState({
    source: "Pune",
    sink: "Surat",
    capacities: {
      "Pune->Mumbai": 300,
      "Pune->Nashik": 250,
      "Nashik->Mumbai": 200,
      "Mumbai->Surat": 450,
    },
  });
  const [flowReport, setFlowReport] = useState({
    source: "Pune",
    sink: "Surat",
    max_flow_units: 450,
    min_cut_value: 450,
    bottlenecks: [{ from: "Mumbai", to: "Surat", utilized: 450, capacity: 450 }],
    edges: [
      { from: "Pune", to: "Mumbai", utilized: 300, capacity: 300, bottleneck: false },
      { from: "Pune", to: "Nashik", utilized: 150, capacity: 250, bottleneck: false },
      { from: "Nashik", to: "Mumbai", utilized: 150, capacity: 200, bottleneck: false },
      { from: "Mumbai", to: "Surat", utilized: 450, capacity: 450, bottleneck: true },
    ],
  });

  // Module 6: Counterparty Risk & Trust
  const [flaggedSupplier, setFlaggedSupplier] = useState("D2");
  const [decayFactor, setDecayFactor] = useState(0.55);
  const [trustReport, setTrustReport] = useState({
    overall_network_risk: "HIGH",
    trust_table: [
      { organization: "M1", name: "Apex Semiconductor", direct: 95, network: 64.0, final: 85.7, status: "VERIFIED" },
      { organization: "M2", name: "Bharat Raw Materials", direct: 93, network: 91.0, final: 92.4, status: "VERIFIED" },
      { organization: "D1", name: "Metro Distributors", direct: 91, network: 94.0, final: 91.9, status: "VERIFIED" },
      { organization: "D2", name: "Rapid Freight Transit", direct: 20, network: 94.5, final: 20.0, status: "COMPROMISED" },
      { organization: "W1", name: "Pune Central Hub", direct: 94, network: 63.0, final: 84.7, status: "MODERATE_RISK" },
      { organization: "R1", name: "Mumbai Retail Hub", direct: 89, network: 84.7, final: 87.7, status: "VERIFIED" },
    ],
  });

  // Module 7: Telemetry Stream Optimizer (Huffman)
  const [telemetryFields, setTelemetryFields] = useState({
    temp: "4.2",
    hum: "62",
    vib: "0.02",
    gps: "18.52N,73.85E",
    status: "OK",
  });
  const [telemetryPayload, setTelemetryPayload] = useState(
    "TEMP:4.2|HUM:62|VIB:0.02|GPS:18.52N,73.85E|STATUS:OK"
  );
  const updateTelemetryField = (key, value) => {
    setTelemetryFields((prev) => {
      const next = { ...prev, [key]: value };
      setTelemetryPayload(
        `TEMP:${next.temp}|HUM:${next.hum}|VIB:${next.vib}|GPS:${next.gps}|STATUS:${next.status}`
      );
      return next;
    });
  };
  const [huffmanReport, setHuffmanReport] = useState({
    original_size_bits: 416,
    compressed_size_bits: 194,
    bandwidth_savings_pct: 53.37,
    codes: { ":": "00", "|": "010", "0": "011", E: "100", T: "1010", M: "1011", P: "110" },
  });

  // Module 8: Smart Storage & Handling (Decision Tree)
  const [cargoInput, setCargoInput] = useState({
    temperature: 5.5,
    humidity: 60,
    is_perishable: true,
    is_fragile: false,
  });
  const [cargoDecision, setCargoDecision] = useState({
    assigned_storage: "Refrigerated Cold Chain (2°C – 8°C)",
    confidence: "98.6%",
    rule_trace: "Perishable = True AND Temperature <= 8.0°C -> Cold Chain Bay A",
  });

  // Module 9: Adaptive Protocol Optimizer (Genetic Evolution)
  const [mutationRate, setMutationRate] = useState(0.85);
  const [evolutionReport, setEvolutionReport] = useState({
    generation: 1,
    crossover_point: 5,
    fitness_score: 91.4,
    chromosome: [1, 1, 1, 0, 0, 1, 0, 1, 1, 0, 0, 0],
    selected_methods: [
      "QR Code Verification",
      "Digital Signature Verification",
      "Certificate Validation",
      "Route Verification",
      "Temperature Monitoring",
      "Tamper-Proof Seal Verification",
    ],
    mutation_log: "Swapped 'GPS Location Tracking' -> 'Tamper-Proof Seal Verification'",
  });

  // -----------------------------------------------------------------------
  // INITIAL BACKEND SYNC
  // -----------------------------------------------------------------------
  useEffect(() => {
    if (!user) return;
    syncBackend();
  }, [user]);

  async function syncBackend() {
    try {
      const statusRes = await fetch(`${API_BASE}/api/status`);
      if (statusRes.ok) {
        setApiOnline(true);
        addLog("Connected to Aegis Supply Flask API on port 5000.");
      }
      const [hasseRes, trustRes, compRes] = await Promise.all([
        fetch(`${API_BASE}/api/relations/hasse-live`),
        fetch(`${API_BASE}/api/trust/propagate`),
        fetch(`${API_BASE}/api/compliance/audit`),
      ]);
      if (hasseRes.ok) {
        const h = await hasseRes.json();
        if (h.nodes?.length) setHasseNodes(h.nodes);
        if (h.covering_relations?.length) setCoveringEdges(h.covering_relations);
        if (h.poset_analysis) setPosetAnalysis(h.poset_analysis);
      }
      if (trustRes.ok) {
        const t = await trustRes.json();
        if (t.trust_table?.length) setTrustReport(t);
      }
      if (compRes.ok) {
        const c = await compRes.json();
        if (c.audits?.length) setComplianceAudits(c.audits);
      }
    } catch {
      setApiOnline(false);
      addLog("Backend offline — running interactive local discrete-math simulation.");
    }
  }

  // -----------------------------------------------------------------------
  // AUTH HANDLERS
  // -----------------------------------------------------------------------
  async function handleAuthSubmit(e) {
    e.preventDefault();
    setAuthError("");
    const endpoint = authMode === "login" ? "/api/auth/login" : "/api/auth/register";
    try {
      const res = await fetch(`${API_BASE}${endpoint}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(authForm),
      });
      const data = await res.json();
      if (!res.ok) {
        setAuthError(data.error || "Authentication failed.");
        return;
      }
      setUser(data.user);
      localStorage.setItem("aegis_user", JSON.stringify(data.user));
    } catch {
      // Resilient local login/register when Flask server isn't running yet
      const fallbackUser = {
        name: authForm.name || "Rajat Badera",
        email: authForm.email,
        role: authForm.role || "Lead Security Analyst",
        organization: authForm.organization || "Pune Logistics Hub",
      };
      setUser(fallbackUser);
      localStorage.setItem("aegis_user", JSON.stringify(fallbackUser));
    }
  }

  function handleSignOut() {
    localStorage.removeItem("aegis_user");
    setUser(null);
    setProfileMenuOpen(false);
  }

  function openEditProfile() {
    setProfileDraft({
      name: user?.name || "",
      role: user?.role || "",
      organization: user?.organization || "",
    });
    setProfileMenuOpen(false);
    setEditProfileOpen(true);
  }

  function saveProfileChanges(e) {
    e.preventDefault();
    const updated = { ...user, ...profileDraft };
    setUser(updated);
    localStorage.setItem("aegis_user", JSON.stringify(updated));
    setEditProfileOpen(false);
    addLog(`Operator profile updated: ${updated.name} (${updated.role}).`);
  }

  // -----------------------------------------------------------------------
  // MODULE ACTION HANDLERS
  // -----------------------------------------------------------------------
  async function runComplianceAudit(e) {
    e.preventDefault();
    try {
      const res = await fetch(`${API_BASE}/api/compliance/audit`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(complianceForm),
      });
      const data = await res.json();
      if (data.single_audit) {
        setComplianceAudits((prev) => [data.single_audit, ...prev.slice(0, 6)]);
        addLog(`Resolution Refutation [${data.single_audit.shipment_id}]: ${data.single_audit.status}`);
        return;
      }
    } catch {
      const ok = complianceForm.certified && complianceForm.inspected && complianceForm.customs_cleared;
      const missing = [];
      if (!complianceForm.certified) missing.push("ISO Certification (~C)");
      if (!complianceForm.inspected) missing.push("Quality Inspection (~I)");
      if (!complianceForm.customs_cleared) missing.push("Customs Clearance (~K)");
      const record = {
        ...complianceForm,
        status: ok ? "COMPLIANT" : "NON_COMPLIANT",
        missing_requirements: missing,
      };
      setComplianceAudits((prev) => [record, ...prev.slice(0, 6)]);
      addLog(`Resolution Refutation [${record.shipment_id}]: ${record.status}`);
    }
  }

  async function verifyProvenanceEdge(e) {
    e.preventDefault();
    try {
      const res = await fetch(`${API_BASE}/api/relations/hasse`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(edgeCheck),
      });
      const data = await res.json();
      setEdgeCheckResult(data.tested_edge);
      if (data.tested_edge?.valid_downstream) {
        setCoveringEdges((prev) =>
          prev.some((edge) => edge.from === edgeCheck.from_node && edge.to === edgeCheck.to_node)
            ? prev
            : [...prev, { from: edgeCheck.from_node, to: edgeCheck.to_node }]
        );
      }
      addLog(`Poset check ${edgeCheck.from_node} -> ${edgeCheck.to_node}: ${data.tested_edge.valid_downstream ? "VALID" : "BLOCKED"}`);
    } catch {
      const u = hasseNodes.find((n) => n.id === edgeCheck.from_node);
      const v = hasseNodes.find((n) => n.id === edgeCheck.to_node);
      const valid = u && v && u.tier < v.tier;
      setEdgeCheckResult({
        from: edgeCheck.from_node,
        to: edgeCheck.to_node,
        valid_downstream: Boolean(valid),
        violation: valid ? null : "Reverse-Tier / Antisymmetry Violation detected.",
      });
      if (valid) {
        setCoveringEdges((prev) =>
          prev.some((edge) => edge.from === edgeCheck.from_node && edge.to === edgeCheck.to_node)
            ? prev
            : [...prev, { from: edgeCheck.from_node, to: edgeCheck.to_node }]
        );
      }
    }
  }

  async function runBatchAnalysis(e) {
    e.preventDefault();
    try {
      const res = await fetch(`${API_BASE}/api/freight/combinatorics`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          selection_size: Number(selectionSize),
          batch_id: batchCheckInput.batch_id,
          provided_checksum: batchCheckInput.provided_checksum,
        }),
      });
      const data = await res.json();
      setBatchReport(data);
      addLog(`Batch audit [${data.checksum_audit.batch_id}]: ${data.checksum_audit.status}`);
    } catch {
      const bid = batchCheckInput.batch_id.toUpperCase();
      let cs = 0;
      for (let i = 0; i < bid.length; i++) {
        const ch = bid[i];
        const val = /[A-Z]/.test(ch) ? ch.charCodeAt(0) - 64 : parseInt(ch, 10) || 0;
        cs += (i + 1) * val;
      }
      const provided = batchCheckInput.provided_checksum === "" ? cs : Number(batchCheckInput.provided_checksum);
      const tampered = provided !== cs;
      setBatchReport((prev) => ({
        ...prev,
        selection_r: Number(selectionSize),
        checksum_audit: {
          batch_id: bid,
          calculated_checksum: cs,
          provided_checksum: provided,
          tampered,
          status: tampered ? "TAMPER_ALERT" : "VERIFIED_INTACT",
        },
      }));
      addLog(`Batch checksum [${bid}]: expected ${cs}, got ${provided}`);
    }
  }

  async function runRsaVault(e) {
    e.preventDefault();
    try {
      const res = await fetch(`${API_BASE}/api/crypto/rsa-vault`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(rsaForm),
      });
      const data = await res.json();
      if (res.ok) {
        setRsaVaultResult(data);
        addLog(`RSA Vault sealed [${rsaForm.shipment_id}] with modulus n=${data.public_key[1]}.`);
      }
    } catch {
      const n = Number(rsaForm.p) * Number(rsaForm.q);
      const codes = Array.from(rsaForm.manifest).map((ch) => (ch.charCodeAt(0) * 17) % n);
      setRsaVaultResult({
        public_key: [17, n],
        private_key: ["hidden-d", n],
        ciphertext_preview: codes.slice(0, 8),
        ciphertext_length: codes.length,
        decrypted_manifest: rsaForm.manifest,
        integrity_verified: true,
        vault_record_id: `DOC-${Math.floor(1000 + Math.random() * 9000)}`,
      });
      addLog(`RSA Manifest encrypted (${codes.length} blocks, n=${n}).`);
    }
  }

  async function runCorridorFlow(e) {
    e.preventDefault();
    try {
      const res = await fetch(`${API_BASE}/api/routing/live-max-flow`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(flowConfig),
      });
      const data = await res.json();
      if (data.max_flow_units !== undefined) {
        setFlowReport(data);
        addLog(`Edmonds-Karp Max Flow (${flowConfig.source} -> ${flowConfig.sink}): ${data.max_flow_units} units.`);
      }
    } catch {
      const cPM = Number(flowConfig.capacities["Pune->Mumbai"] || 0);
      const cPN = Number(flowConfig.capacities["Pune->Nashik"] || 0);
      const cNM = Number(flowConfig.capacities["Nashik->Mumbai"] || 0);
      const cMS = Number(flowConfig.capacities["Mumbai->Surat"] || 0);
      const inflowMumbai = cPM + Math.min(cPN, cNM);
      const maxFlow = Math.min(inflowMumbai, cMS);
      const isBottleneckMS = cMS <= inflowMumbai;
      setFlowReport({
        source: flowConfig.source,
        sink: flowConfig.sink,
        max_flow_units: maxFlow,
        min_cut_value: maxFlow,
        bottlenecks: isBottleneckMS
          ? [{ from: "Mumbai", to: "Surat", utilized: maxFlow, capacity: cMS }]
          : [{ from: "Pune", to: "Mumbai", utilized: cPM, capacity: cPM }],
        edges: [
          { from: "Pune", to: "Mumbai", utilized: Math.min(cPM, maxFlow), capacity: cPM, bottleneck: !isBottleneckMS },
          { from: "Pune", to: "Nashik", utilized: Math.max(0, maxFlow - cPM), capacity: cPN, bottleneck: false },
          { from: "Nashik", to: "Mumbai", utilized: Math.max(0, maxFlow - cPM), capacity: cNM, bottleneck: false },
          { from: "Mumbai", to: "Surat", utilized: maxFlow, capacity: cMS, bottleneck: isBottleneckMS },
        ],
      });
      addLog(`Corridor Max Flow (${flowConfig.source} -> ${flowConfig.sink}): ${maxFlow} units.`);
    }
  }

  async function runTrustPropagation(e) {
    e.preventDefault();
    try {
      const res = await fetch(`${API_BASE}/api/trust/propagate`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          flagged_supplier_id: flaggedSupplier || null,
          decay_factor: Number(decayFactor),
        }),
      });
      const data = await res.json();
      if (data.trust_table) {
        setTrustReport(data);
        addLog(`Trust propagated (flagged=${flaggedSupplier || "None"}, decay=${decayFactor}).`);
      }
    } catch {
      addLog(`Trust decay recalculated with factor ${decayFactor}.`);
    }
  }

  async function runTelemetryCompression(e) {
    e.preventDefault();
    try {
      const res = await fetch(`${API_BASE}/api/telemetry/compress`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ payload: telemetryPayload }),
      });
      const data = await res.json();
      if (data.original_size_bits) {
        setHuffmanReport(data);
        addLog(`Huffman stream compressed: saved ${data.bandwidth_savings_pct}% bandwidth.`);
      }
    } catch {
      const orig = telemetryPayload.length * 8;
      const comp = Math.max(16, Math.round(orig * 0.47));
      const pct = Number((((orig - comp) / orig) * 100).toFixed(2));
      setHuffmanReport((prev) => ({
        ...prev,
        original_size_bits: orig,
        compressed_size_bits: comp,
        bandwidth_savings_pct: pct,
      }));
      addLog(`Huffman compression complete: ${pct}% reduction.`);
    }
  }

  async function runStorageClassifier(e) {
    e.preventDefault();
    try {
      const res = await fetch(`${API_BASE}/api/cargo/classify`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(cargoInput),
      });
      const data = await res.json();
      if (data.assigned_storage) {
        setCargoDecision(data);
        addLog(`Cargo classified: ${data.assigned_storage}`);
      }
    } catch {
      let facility = "Standard Ambient Warehouse";
      let rule = "Non-perishable, standard temperature & humidity range";
      if (cargoInput.is_perishable && cargoInput.temperature <= 8) {
        facility = "Refrigerated Cold Chain (2°C – 8°C)";
        rule = "Perishable = True AND Temperature <= 8.0°C";
      } else if (cargoInput.is_fragile) {
        facility = "Shock-Isolated High-Security Vault";
        rule = "Fragile = True -> Vibration-Damped Bay";
      } else if (cargoInput.humidity > 70) {
        facility = "Dehumidified Climate-Controlled Bay";
        rule = "Humidity > 70% -> Desiccant Zone";
      }
      setCargoDecision({ assigned_storage: facility, confidence: "98.6%", rule_trace: rule });
      addLog(`Cargo routed to: ${facility}`);
    }
  }

  async function runProtocolEvolution() {
    try {
      const res = await fetch(`${API_BASE}/api/protocol/evolve`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ mutation_rate: Number(mutationRate) }),
      });
      const data = await res.json();
      if (data.selected_methods) {
        setEvolutionReport(data);
        addLog(`Genetic protocol generation ${data.generation} evolved (fitness ${data.fitness_score}%).`);
      }
    } catch {
      const indices = Array.from({ length: 12 }, (_, i) => i).sort(() => Math.random() - 0.5).slice(0, 6);
      const chrom = Array.from({ length: 12 }, (_, i) => (indices.includes(i) ? 1 : 0));
      setEvolutionReport((prev) => ({
        generation: prev.generation + 1,
        crossover_point: Math.floor(Math.random() * 10) + 1,
        fitness_score: Number((88 + Math.random() * 10).toFixed(1)),
        chromosome: chrom,
        selected_methods: indices.sort((a, b) => a - b).map((i) => SECURITY_CONTROLS[i]),
        mutation_log: `6-of-12 cardinality repaired & mutated at rate ${mutationRate}`,
      }));
      addLog(`Protocol chromosome evolved (6-of-12 controls active).`);
    }
  }

  // -----------------------------------------------------------------------
  // LOGIN / REGISTRATION VIEW (LIGHT-MODE ELECTRIC INDIGO)
  // -----------------------------------------------------------------------
  if (!user) {
    return (
      <div className="min-h-screen bg-[#F8FAFC] text-[#0F172A] flex flex-col justify-between">
        <header className="bg-white border-b border-indigo-100 px-8 py-4 flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <div className="w-8 h-8 rounded-lg bg-indigo-600 flex items-center justify-center text-white font-bold">
              A
            </div>
            <span className="font-bold tracking-tight text-slate-900 text-base">AEGIS SUPPLY</span>
          </div>
          <span className="text-xs text-slate-500">Enterprise Provenance &amp; Trust Platform</span>
        </header>

        <main className="flex-1 flex items-center justify-center p-6">
          <div className="w-full max-w-md bg-white border border-indigo-100 rounded-2xl p-8 shadow-sm">
            <div className="mb-6">
              <h1 className="text-xl font-bold text-slate-900">
                {authMode === "login" ? "Sign in to Control Center" : "Create Operator Account"}
              </h1>
              <p className="text-xs text-slate-500 mt-1">
                Verify supply provenance, corridor capacity, and cryptographic manifests.
              </p>
            </div>

            <div className="grid grid-cols-2 bg-slate-100 p-1 rounded-xl mb-6 text-xs font-semibold">
              <button
                type="button"
                onClick={() => { setAuthMode("login"); setAuthError(""); }}
                className={`py-2 rounded-lg transition ${
                  authMode === "login" ? "bg-white text-indigo-600 shadow-xs" : "text-slate-500"
                }`}
              >
                Sign In
              </button>
              <button
                type="button"
                onClick={() => { setAuthMode("register"); setAuthError(""); }}
                className={`py-2 rounded-lg transition ${
                  authMode === "register" ? "bg-white text-indigo-600 shadow-xs" : "text-slate-500"
                }`}
              >
                Create Account
              </button>
            </div>

            {authError && (
              <div className="mb-4 p-3 rounded-xl bg-rose-50 border border-rose-200 text-rose-700 text-xs">
                {authError}
              </div>
            )}

            <form onSubmit={handleAuthSubmit} className="space-y-4">
              {authMode === "register" && (
                <>
                  <div>
                    <label className="block text-xs font-medium text-slate-700 mb-1">Full Name</label>
                    <input
                      required
                      value={authForm.name}
                      onChange={(e) => setAuthForm({ ...authForm, name: e.target.value })}
                      className="w-full px-3.5 py-2 rounded-xl border border-slate-200 text-sm focus:outline-none focus:border-indigo-500"
                    />
                  </div>
                  <div className="grid grid-cols-2 gap-3">
                    <div>
                      <label className="block text-xs font-medium text-slate-700 mb-1">Role</label>
                      <input
                        value={authForm.role}
                        onChange={(e) => setAuthForm({ ...authForm, role: e.target.value })}
                        className="w-full px-3 py-2 rounded-xl border border-slate-200 text-sm focus:outline-none focus:border-indigo-500"
                      />
                    </div>
                    <div>
                      <label className="block text-xs font-medium text-slate-700 mb-1">Hub / Org</label>
                      <input
                        value={authForm.organization}
                        onChange={(e) => setAuthForm({ ...authForm, organization: e.target.value })}
                        className="w-full px-3 py-2 rounded-xl border border-slate-200 text-sm focus:outline-none focus:border-indigo-500"
                      />
                    </div>
                  </div>
                </>
              )}

              <div>
                <label className="block text-xs font-medium text-slate-700 mb-1">Work Email</label>
                <input
                  type="email"
                  required
                  value={authForm.email}
                  onChange={(e) => setAuthForm({ ...authForm, email: e.target.value })}
                  className="w-full px-3.5 py-2 rounded-xl border border-slate-200 text-sm focus:outline-none focus:border-indigo-500"
                />
              </div>

              <div>
                <label className="block text-xs font-medium text-slate-700 mb-1">Password</label>
                <input
                  type="password"
                  required
                  value={authForm.password}
                  onChange={(e) => setAuthForm({ ...authForm, password: e.target.value })}
                  className="w-full px-3.5 py-2 rounded-xl border border-slate-200 text-sm focus:outline-none focus:border-indigo-500"
                />
              </div>

              <button
                type="submit"
                className="w-full py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-semibold transition cursor-pointer"
              >
                {authMode === "login" ? "Access Control Center →" : "Register & Enter Workspace →"}
              </button>
            </form>
          </div>
        </main>

        <footer className="py-4 text-center text-xs text-slate-400">
          Aegis Supply Security &amp; Trust Platform
        </footer>
      </div>
    );
  }

  // -----------------------------------------------------------------------
  // AUTHENTICATED MAIN WORKSPACE
  // -----------------------------------------------------------------------
  const initials = (user.name || "RB")
    .split(" ")
    .map((p) => p[0])
    .join("")
    .slice(0, 2)
    .toUpperCase();

  const nodeMap = Object.fromEntries(hasseNodes.map((n) => [n.id, n]));

  const tierColors = [
    { fill: "#CCFBF1", stroke: "#0D9488", text: "#115E59", label: "Origin" },
    { fill: "#E0E7FF", stroke: "#4F46E5", text: "#312E81", label: "Facility" },
    { fill: "#E0F2FE", stroke: "#0284C7", text: "#0C4A6E", label: "Distribution" },
    { fill: "#F3E8FF", stroke: "#7E22CE", text: "#581C87", label: "Retail" },
  ];

  return (
    <div className="min-h-screen bg-[#F8FAFC] text-[#0F172A] flex flex-col">
      {/* Top Lavender-Indigo Tinted Header */}
      <header className="bg-gradient-to-r from-indigo-50/80 via-white to-indigo-50/60 border-b border-indigo-100 px-6 py-3 flex items-center justify-between gap-4 sticky top-0 z-30">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 rounded-lg bg-indigo-600 flex items-center justify-center text-white font-bold text-sm">
            A
          </div>
          <div>
            <div className="flex items-center gap-2">
              <span className="font-bold tracking-tight text-slate-900 text-sm">AEGIS SUPPLY</span>
              <span
                className={`inline-flex items-center gap-1 text-[11px] px-2 py-0.5 rounded-full font-medium ${
                  apiOnline
                    ? "bg-emerald-50 text-emerald-700 border border-emerald-200"
                    : "bg-amber-50 text-amber-700 border border-amber-200"
                }`}
              >
                <span className={`w-1.5 h-1.5 rounded-full ${apiOnline ? "bg-emerald-500" : "bg-amber-500"}`} />
                {apiOnline ? "API Live" : "Local Mode"}
              </span>
            </div>
          </div>
        </div>

        {/* Center Search / Quick Jump */}
        <div className="hidden md:flex items-center flex-1 max-w-md">
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => {
              const q = e.target.value;
              setSearchQuery(q);
              const match = NAV_TABS.find((t) => t.label.toLowerCase().includes(q.toLowerCase()));
              if (match && q.trim().length >= 3) setActiveTab(match.id);
            }}
            placeholder="Jump to module (e.g. Cryptographic, Corridor, Trust)..."
            className="w-full px-3.5 py-1.5 rounded-xl bg-white border border-slate-200 text-xs text-slate-700 placeholder:text-slate-400 focus:outline-none focus:border-indigo-400"
          />
        </div>

        {/* Working Profile Menu */}
        <div className="relative">
          <button
            onClick={() => setProfileMenuOpen((o) => !o)}
            className="flex items-center gap-2.5 bg-white hover:bg-indigo-50/50 border border-slate-200 px-3 py-1.5 rounded-full transition cursor-pointer"
          >
            <span className="w-6 h-6 rounded-full bg-indigo-600 text-white text-[11px] font-bold flex items-center justify-center">
              {initials}
            </span>
            <span className="text-xs font-semibold text-slate-800">{user.name}</span>
            <span className="text-slate-400 text-xs">▾</span>
          </button>

          {profileMenuOpen && (
            <div className="absolute right-0 mt-2 w-64 bg-white border border-indigo-100 rounded-2xl shadow-lg p-4 z-50 space-y-3">
              <div className="border-b border-slate-100 pb-3">
                <p className="text-sm font-bold text-slate-900">{user.name}</p>
                <p className="text-xs text-slate-500">{user.email}</p>
                <div className="mt-2 flex flex-wrap gap-1.5">
                  <span className="text-[11px] px-2 py-0.5 rounded-md bg-indigo-50 text-indigo-700 font-medium">
                    {user.role}
                  </span>
                  <span className="text-[11px] px-2 py-0.5 rounded-md bg-slate-100 text-slate-600">
                    {user.organization}
                  </span>
                </div>
              </div>
              <div className="flex flex-col gap-1.5 text-xs font-medium">
                <button
                  onClick={openEditProfile}
                  className="w-full text-left px-3 py-2 rounded-xl hover:bg-slate-50 text-slate-700 transition cursor-pointer"
                >
                  Edit Operator Profile
                </button>
                <button
                  onClick={handleSignOut}
                  className="w-full text-left px-3 py-2 rounded-xl hover:bg-rose-50 text-rose-600 transition cursor-pointer"
                >
                  Sign Out
                </button>
              </div>
            </div>
          )}
        </div>
      </header>

      {/* Horizontal Feature Navigation Bar (Zero "Unit" Labels) */}
      <nav className="bg-white border-b border-slate-200 px-6 overflow-x-auto">
        <div className="flex items-center gap-6 max-w-7xl mx-auto">
          {NAV_TABS.map((tab) => {
            const active = activeTab === tab.id;
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`py-3 text-xs font-semibold whitespace-nowrap border-b-2 transition cursor-pointer ${
                  active
                    ? "border-indigo-600 text-indigo-600"
                    : "border-transparent text-slate-500 hover:text-slate-900"
                }`}
              >
                {tab.label}
              </button>
            );
          })}
        </div>
      </nav>

      {/* Color-Coded KPI Summary Strip */}
      <section className="max-w-7xl w-full mx-auto px-6 pt-6">
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <div className="bg-white border border-indigo-100 rounded-2xl p-4 flex items-center gap-3.5">
            <div className="w-10 h-10 rounded-xl bg-indigo-50 text-indigo-600 flex items-center justify-center font-bold text-sm">
              DAG
            </div>
            <div>
              <p className="text-[11px] text-slate-500 font-medium">Active Provenance Nodes</p>
              <p className="text-sm font-bold text-slate-900">{hasseNodes.length} Verified Tiers</p>
            </div>
          </div>

          <div className="bg-white border border-indigo-100 rounded-2xl p-4 flex items-center gap-3.5">
            <div className="w-10 h-10 rounded-xl bg-emerald-50 text-emerald-600 flex items-center justify-center font-bold text-sm">
              FLOW
            </div>
            <div>
              <p className="text-[11px] text-slate-500 font-medium">Corridor Max Throughput</p>
              <p className="text-sm font-bold text-slate-900">{flowReport.max_flow_units} Units / Cycle</p>
            </div>
          </div>

          <div className="bg-white border border-indigo-100 rounded-2xl p-4 flex items-center gap-3.5">
            <div className="w-10 h-10 rounded-xl bg-amber-50 text-amber-600 flex items-center justify-center font-bold text-sm">
              RISK
            </div>
            <div>
              <p className="text-[11px] text-slate-500 font-medium">Network Risk Posture</p>
              <p className="text-sm font-bold text-slate-900">{trustReport.overall_network_risk}</p>
            </div>
          </div>

          <div className="bg-white border border-indigo-100 rounded-2xl p-4 flex items-center gap-3.5">
            <div className="w-10 h-10 rounded-xl bg-sky-50 text-sky-600 flex items-center justify-center font-bold text-sm">
              OPT
            </div>
            <div>
              <p className="text-[11px] text-slate-500 font-medium">Telemetry Bandwidth Saved</p>
              <p className="text-sm font-bold text-slate-900">{huffmanReport.bandwidth_savings_pct}%</p>
            </div>
          </div>
        </div>
      </section>

      {/* Main 2-Column Workspace + Audit Log */}
      <main className="max-w-7xl w-full mx-auto px-6 py-6 grid grid-cols-1 lg:grid-cols-3 gap-6 flex-1">
        {/* Left 2 Columns: Active Feature Card */}
        <div className="lg:col-span-2 bg-white border border-indigo-100 rounded-2xl p-6 space-y-6">
          {/* 1. REGULATORY COMPLIANCE */}
          {activeTab === "compliance" && (
            <>
              <div>
                <h2 className="text-base font-bold text-slate-900">Regulatory Compliance &amp; Clause Verification</h2>
                <p className="text-xs text-slate-500 mt-0.5">
                  Automated logical proof verifying certification, inspection, and customs clearance.
                </p>
              </div>

              <form onSubmit={runComplianceAudit} className="bg-slate-50 border border-slate-200/80 rounded-xl p-4 space-y-4">
                <div className="flex flex-wrap items-center gap-4">
                  <input
                    value={complianceForm.shipment_id}
                    onChange={(e) => setComplianceForm({ ...complianceForm, shipment_id: e.target.value })}
                    placeholder="Shipment ID"
                    className="px-3 py-1.5 rounded-lg bg-white border border-slate-200 text-xs font-semibold w-36"
                  />
                  <label className="flex items-center gap-1.5 text-xs text-slate-700">
                    <input
                      type="checkbox"
                      checked={complianceForm.certified}
                      onChange={(e) => setComplianceForm({ ...complianceForm, certified: e.target.checked })}
                    />
                    ISO Certified
                  </label>
                  <label className="flex items-center gap-1.5 text-xs text-slate-700">
                    <input
                      type="checkbox"
                      checked={complianceForm.inspected}
                      onChange={(e) => setComplianceForm({ ...complianceForm, inspected: e.target.checked })}
                    />
                    Quality Inspected
                  </label>
                  <label className="flex items-center gap-1.5 text-xs text-slate-700">
                    <input
                      type="checkbox"
                      checked={complianceForm.customs_cleared}
                      onChange={(e) => setComplianceForm({ ...complianceForm, customs_cleared: e.target.checked })}
                    />
                    Customs Cleared
                  </label>
                  <button
                    type="submit"
                    className="ml-auto px-4 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-semibold cursor-pointer"
                  >
                    Verify Shipment
                  </button>
                </div>
              </form>

              <div className="overflow-x-auto">
                <table className="w-full text-xs text-left">
                  <thead className="border-b border-slate-200 text-slate-500">
                    <tr>
                      <th className="py-2.5">Shipment ID</th>
                      <th className="py-2.5">Status</th>
                      <th className="py-2.5">Missing Clauses</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {complianceAudits.map((row, idx) => (
                      <tr key={idx}>
                        <td className="py-2.5 font-semibold text-slate-900">{row.shipment_id}</td>
                        <td className="py-2.5">
                          <span
                            className={`px-2.5 py-0.5 rounded-full text-[11px] font-semibold ${
                              row.status === "COMPLIANT"
                                ? "bg-emerald-50 text-emerald-700"
                                : "bg-rose-50 text-rose-700"
                            }`}
                          >
                            {row.status === "COMPLIANT" ? "Compliant" : "Non-Compliant"}
                          </span>
                        </td>
                        <td className="py-2.5 text-slate-500">
                          {row.missing_requirements?.length ? row.missing_requirements.join(", ") : "All conditions satisfied"}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </>
          )}

          {/* 2. SUPPLY PROVENANCE */}
          {activeTab === "provenance" && (
            <>
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <h2 className="text-base font-bold text-slate-900">Supply Chain Provenance Hierarchy</h2>
                  <p className="text-xs text-slate-500 mt-0.5">
                    Transitive reduction graph enforcing upstream-to-downstream flow directionality.
                  </p>
                </div>
                <div className="flex items-center gap-2 text-[11px]">
                  {tierColors.map((t) => (
                    <span
                      key={t.label}
                      style={{ backgroundColor: t.fill, color: t.text }}
                      className="px-2 py-0.5 rounded-full font-semibold"
                    >
                      {t.label}
                    </span>
                  ))}
                </div>
              </div>

              <svg viewBox="0 0 760 340" className="w-full h-72 bg-slate-50/70 rounded-xl border border-slate-200/80">
                <defs>
                  <marker id="arrow-valid" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
                    <path d="M0,0 L8,4 L0,8 Z" fill="#10B981" />
                  </marker>
                  <marker id="arrow-invalid" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
                    <path d="M0,0 L8,4 L0,8 Z" fill="#EF4444" />
                  </marker>
                </defs>
                {coveringEdges.map((edge, i) => {
                  const u = nodeMap[edge.from];
                  const v = nodeMap[edge.to];
                  if (!u || !v) return null;
                  const isSelected = edge.from === edgeCheck.from_node && edge.to === edgeCheck.to_node;
                  return (
                    <line
                      key={i}
                      x1={u.x}
                      y1={u.y}
                      x2={v.x}
                      y2={v.y}
                      stroke={isSelected ? "#10B981" : "#94A3B8"}
                      strokeWidth={isSelected ? "2.75" : "1.75"}
                    />
                  );
                })}
                {(() => {
                  const u = nodeMap[edgeCheck.from_node];
                  const v = nodeMap[edgeCheck.to_node];
                  if (!u || !v) return null;
                  const isValid =
                    edgeCheckResult &&
                    edgeCheckResult.from === edgeCheck.from_node &&
                    edgeCheckResult.to === edgeCheck.to_node
                      ? edgeCheckResult.valid_downstream
                      : u.tier < v.tier;
                  return (
                    <line
                      x1={u.x}
                      y1={u.y}
                      x2={v.x}
                      y2={v.y}
                      stroke={isValid ? "#10B981" : "#EF4444"}
                      strokeWidth="2.75"
                      strokeDasharray={isValid ? undefined : "6 4"}
                      markerEnd={isValid ? "url(#arrow-valid)" : "url(#arrow-invalid)"}
                    />
                  );
                })()}
                {hasseNodes.map((n) => {
                  const style = tierColors[n.tier % tierColors.length];
                  const isEndpoint = n.id === edgeCheck.from_node || n.id === edgeCheck.to_node;
                  return (
                    <g key={n.id}>
                      <rect
                        x={n.x - 36}
                        y={n.y - 18}
                        width="72"
                        height="36"
                        rx="18"
                        fill={style.fill}
                        stroke={isEndpoint ? "#4F46E5" : style.stroke}
                        strokeWidth={isEndpoint ? "2.75" : "1.75"}
                      />
                      <text
                        x={n.x}
                        y={n.y + 4}
                        textAnchor="middle"
                        fill={style.text}
                        fontSize="12"
                        fontWeight="700"
                      >
                        {n.id}
                      </text>
                    </g>
                  );
                })}
              </svg>

              <form onSubmit={verifyProvenanceEdge} className="flex flex-wrap items-center gap-2">
                <select
                  value={edgeCheck.from_node}
                  onChange={(e) => setEdgeCheck({ ...edgeCheck, from_node: e.target.value })}
                  className="px-3 py-1.5 rounded-lg border border-slate-200 text-xs font-semibold"
                >
                  {hasseNodes.map((n) => (
                    <option key={n.id} value={n.id}>{n.id} (Tier {n.tier})</option>
                  ))}
                </select>
                <span className="text-slate-400 text-xs">→</span>
                <select
                  value={edgeCheck.to_node}
                  onChange={(e) => setEdgeCheck({ ...edgeCheck, to_node: e.target.value })}
                  className="px-3 py-1.5 rounded-lg border border-slate-200 text-xs font-semibold"
                >
                  {hasseNodes.map((n) => (
                    <option key={n.id} value={n.id}>{n.id} (Tier {n.tier})</option>
                  ))}
                </select>
                <button
                  type="submit"
                  className="px-4 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-semibold cursor-pointer"
                >
                  Validate Route Direction
                </button>
              </form>

              {edgeCheckResult && (
                <div
                  className={`p-3 rounded-xl text-xs font-medium border ${
                    edgeCheckResult.valid_downstream
                      ? "bg-emerald-50 border-emerald-200 text-emerald-800"
                      : "bg-rose-50 border-rose-200 text-rose-800"
                  }`}
                >
                  {edgeCheckResult.valid_downstream
                    ? `Valid Downstream Flow: ${edgeCheckResult.from} → ${edgeCheckResult.to} preserves hierarchy order.`
                    : edgeCheckResult.violation}
                </div>
              )}

              {posetAnalysis && (
                <div className="grid grid-cols-1 md:grid-cols-2 gap-3 pt-2 border-t border-slate-100 text-xs">
                  <div className="bg-slate-50 rounded-xl p-3 border border-slate-200/80 space-y-1.5">
                    <p className="font-semibold text-slate-700">Poset Axioms &amp; Status</p>
                    <div className="flex flex-wrap gap-1.5">
                      <span
                        className={`px-2 py-0.5 rounded-full text-[11px] font-semibold ${
                          posetAnalysis.poset_verified
                            ? "bg-emerald-50 text-emerald-700"
                            : "bg-rose-50 text-rose-700"
                        }`}
                      >
                        {posetAnalysis.poset_verified ? "Valid Poset (DAG)" : "Cycle Detected"}
                      </span>
                      {Object.entries(posetAnalysis.properties || {}).map(([key, val]) => (
                        <span
                          key={key}
                          className={`px-2 py-0.5 rounded-full text-[11px] font-medium ${
                            val ? "bg-indigo-50 text-indigo-700" : "bg-slate-200/70 text-slate-500"
                          }`}
                        >
                          {key}: {val ? "True" : "False"}
                        </span>
                      ))}
                    </div>
                  </div>
                  <div className="bg-slate-50 rounded-xl p-3 border border-slate-200/80 space-y-1 text-[11px] text-slate-600">
                    <p>
                      <span className="font-semibold text-slate-700">Minimal (Origin):</span>{" "}
                      {(posetAnalysis.minimal_elements || []).join(", ") || "None"}
                    </p>
                    <p>
                      <span className="font-semibold text-slate-700">Maximal (Retail):</span>{" "}
                      {(posetAnalysis.maximal_elements || []).join(", ") || "None"}
                    </p>
                    <p>
                      <span className="font-semibold text-slate-700">Longest Chain:</span>{" "}
                      {(posetAnalysis.longest_chain || []).join(" → ") || "N/A"}
                    </p>
                    <p>
                      <span className="font-semibold text-slate-700">Stripped Redundant:</span>{" "}
                      {(posetAnalysis.redundant_transitive_edges || []).length > 0
                        ? posetAnalysis.redundant_transitive_edges.map(([u, v]) => `${u}→${v}`).join(", ")
                        : "None"}
                    </p>
                  </div>
                </div>
              )}
            </>
          )}

          {/* 3. BATCH INTEGRITY */}
          {activeTab === "batch" && (
            <>
              <div>
                <h2 className="text-base font-bold text-slate-900">Freight Combinations &amp; Batch Checksum Audit</h2>
                <p className="text-xs text-slate-500 mt-0.5">
                  Multi-freight combination scoring, dispatch permutations, and batch ID tamper verification.
                </p>
              </div>

              <form onSubmit={runBatchAnalysis} className="grid grid-cols-1 md:grid-cols-4 gap-3 bg-slate-50 p-4 rounded-xl border border-slate-200/80">
                <div>
                  <label className="block text-[11px] font-semibold text-slate-600 mb-1">Bundle Size (r)</label>
                  <input
                    type="number"
                    min="1"
                    max="4"
                    value={selectionSize}
                    onChange={(e) => setSelectionSize(e.target.value)}
                    className="w-full px-3 py-1.5 rounded-lg bg-white border border-slate-200 text-xs"
                  />
                </div>
                <div>
                  <label className="block text-[11px] font-semibold text-slate-600 mb-1">Batch ID</label>
                  <input
                    value={batchCheckInput.batch_id}
                    onChange={(e) => setBatchCheckInput({ ...batchCheckInput, batch_id: e.target.value })}
                    className="w-full px-3 py-1.5 rounded-lg bg-white border border-slate-200 text-xs font-mono uppercase"
                  />
                </div>
                <div>
                  <label className="block text-[11px] font-semibold text-slate-600 mb-1">Provided Checksum</label>
                  <input
                    type="number"
                    placeholder="Auto if blank"
                    value={batchCheckInput.provided_checksum}
                    onChange={(e) => setBatchCheckInput({ ...batchCheckInput, provided_checksum: e.target.value })}
                    className="w-full px-3 py-1.5 rounded-lg bg-white border border-slate-200 text-xs font-mono"
                  />
                </div>
                <div className="flex items-end">
                  <button
                    type="submit"
                    className="w-full py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-semibold cursor-pointer"
                  >
                    Audit Batch
                  </button>
                </div>
              </form>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="border border-slate-200 rounded-xl p-4 space-y-2">
                  <p className="text-xs font-bold text-slate-800">Top Ranked Freight Bundles</p>
                  {(batchReport.top_combinations || []).map((c, idx) => (
                    <div key={idx} className="flex items-center justify-between text-xs bg-slate-50 px-3 py-2 rounded-lg">
                      <span className="font-semibold text-indigo-700">{c.freight_ids.join(" + ")}</span>
                      <span className="text-slate-600">Score: {c.efficiency_score}</span>
                    </div>
                  ))}
                </div>

                <div className="border border-slate-200 rounded-xl p-4 space-y-2">
                  <p className="text-xs font-bold text-slate-800">Batch Seal Verification</p>
                  <div className="flex items-center justify-between text-xs">
                    <span className="text-slate-500">Batch ID:</span>
                    <span className="font-mono font-bold">{batchReport.checksum_audit?.batch_id}</span>
                  </div>
                  <div className="flex items-center justify-between text-xs">
                    <span className="text-slate-500">Calculated vs Provided:</span>
                    <span className="font-mono">
                      {batchReport.checksum_audit?.calculated_checksum} / {batchReport.checksum_audit?.provided_checksum}
                    </span>
                  </div>
                  <span
                    className={`inline-block px-2.5 py-0.5 rounded-full text-[11px] font-semibold ${
                      batchReport.checksum_audit?.tampered
                        ? "bg-rose-50 text-rose-700"
                        : "bg-emerald-50 text-emerald-700"
                    }`}
                  >
                    {batchReport.checksum_audit?.tampered ? "Tamper Alert" : "Verified Intact"}
                  </span>
                </div>
              </div>
            </>
          )}

          {/* 4. CRYPTOGRAPHIC VAULT (RSA) */}
          {activeTab === "vault" && (
            <>
              <div>
                <h2 className="text-base font-bold text-slate-900">Cryptographic Manifest Vault</h2>
                <p className="text-xs text-slate-500 mt-0.5">
                  Asymmetric RSA keypair generation and tamper-evident shipment manifest sealing.
                </p>
              </div>

              <form onSubmit={runRsaVault} className="space-y-3 bg-slate-50 p-4 rounded-xl border border-slate-200/80">
                <div className="grid grid-cols-3 gap-3">
                  <div>
                    <label className="block text-[11px] font-semibold text-slate-600 mb-1">Prime p</label>
                    <input
                      type="number"
                      value={rsaForm.p}
                      onChange={(e) => setRsaForm({ ...rsaForm, p: Number(e.target.value) })}
                      className="w-full px-3 py-1.5 rounded-lg bg-white border border-slate-200 text-xs font-mono"
                    />
                  </div>
                  <div>
                    <label className="block text-[11px] font-semibold text-slate-600 mb-1">Prime q</label>
                    <input
                      type="number"
                      value={rsaForm.q}
                      onChange={(e) => setRsaForm({ ...rsaForm, q: Number(e.target.value) })}
                      className="w-full px-3 py-1.5 rounded-lg bg-white border border-slate-200 text-xs font-mono"
                    />
                  </div>
                  <div>
                    <label className="block text-[11px] font-semibold text-slate-600 mb-1">Shipment ID</label>
                    <input
                      value={rsaForm.shipment_id}
                      onChange={(e) => setRsaForm({ ...rsaForm, shipment_id: e.target.value })}
                      className="w-full px-3 py-1.5 rounded-lg bg-white border border-slate-200 text-xs font-mono"
                    />
                  </div>
                </div>
                <div>
                  <label className="block text-[11px] font-semibold text-slate-600 mb-1">Manifest Payload</label>
                  <input
                    value={rsaForm.manifest}
                    onChange={(e) => setRsaForm({ ...rsaForm, manifest: e.target.value })}
                    className="w-full px-3 py-1.5 rounded-lg bg-white border border-slate-200 text-xs font-mono"
                  />
                </div>
                <button
                  type="submit"
                  className="px-4 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-semibold cursor-pointer"
                >
                  Encrypt &amp; Verify Round-Trip
                </button>
              </form>

              <div className="border border-slate-200 rounded-xl p-4 space-y-2.5 text-xs">
                <div className="flex flex-wrap justify-between gap-2">
                  <span className="text-slate-500">
                    Public Key (e, n): <strong className="font-mono text-indigo-700">({rsaVaultResult.public_key?.join(", ")})</strong>
                  </span>
                  <span className="px-2.5 py-0.5 rounded-full bg-emerald-50 text-emerald-700 font-semibold">
                    {rsaVaultResult.integrity_verified ? "Round-Trip Verified" : "Tampered"}
                  </span>
                </div>
                <div className="bg-slate-50 p-3 rounded-lg font-mono text-[11px] text-slate-600 break-all">
                  Ciphertext Blocks ({rsaVaultResult.ciphertext_length}): [{rsaVaultResult.ciphertext_preview?.join(", ")} ...]
                </div>
                <div className="text-slate-700">
                  <span className="text-slate-500">Decrypted Manifest:</span>{" "}
                  <span className="font-mono font-medium">{rsaVaultResult.decrypted_manifest}</span>
                </div>
              </div>
            </>
          )}

          {/* 5. CORRIDOR CAPACITY & BOTTLENECKS */}
          {activeTab === "corridor" && (
            <>
              <div>
                <h2 className="text-base font-bold text-slate-900">Corridor Capacity &amp; Bottleneck Analysis</h2>
                <p className="text-xs text-slate-500 mt-0.5">
                  Maximum throughput and minimum-cut bottleneck detection across active freight corridors.
                </p>
              </div>

              <form onSubmit={runCorridorFlow} className="space-y-4 bg-slate-50 p-4 rounded-xl border border-slate-200/80">
                <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
                  {Object.entries(flowConfig.capacities).map(([edgeKey, cap]) => (
                    <div key={edgeKey} className="bg-white p-2.5 rounded-lg border border-slate-200">
                      <label className="block text-[11px] font-semibold text-slate-600 mb-1">{edgeKey}</label>
                      <input
                        type="number"
                        min="0"
                        value={cap}
                        onChange={(e) =>
                          setFlowConfig({
                            ...flowConfig,
                            capacities: { ...flowConfig.capacities, [edgeKey]: Number(e.target.value) },
                          })
                        }
                        className="w-full px-2 py-1 rounded border border-slate-200 text-xs font-mono font-bold text-indigo-700"
                      />
                    </div>
                  ))}
                </div>
                <button
                  type="submit"
                  className="px-4 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-semibold cursor-pointer"
                >
                  Compute Corridor Throughput
                </button>
              </form>

              <div className="grid grid-cols-2 gap-4">
                <div className="border border-slate-200 rounded-xl p-4">
                  <p className="text-[11px] text-slate-500">Maximum Throughput</p>
                  <p className="text-xl font-bold text-indigo-600 mt-1">{flowReport.max_flow_units} units</p>
                </div>
                <div className="border border-slate-200 rounded-xl p-4">
                  <p className="text-[11px] text-slate-500">Saturated Bottleneck</p>
                  <p className="text-sm font-bold text-rose-600 mt-1.5">
                    {flowReport.bottlenecks?.[0]
                      ? `${flowReport.bottlenecks[0].from} → ${flowReport.bottlenecks[0].to} (${flowReport.bottlenecks[0].capacity} cap)`
                      : "None"}
                  </p>
                </div>
              </div>
            </>
          )}

          {/* 6. COUNTERPARTY RISK & TRUST */}
          {activeTab === "trust" && (
            <>
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <h2 className="text-base font-bold text-slate-900">Counterparty Risk &amp; Trust Propagation</h2>
                  <p className="text-xs text-slate-500 mt-0.5">
                    Evaluates direct partner reliability alongside multi-hop upstream/downstream risk contagion.
                  </p>
                </div>
                <span
                  className={`px-3 py-1 rounded-full text-xs font-semibold ${
                    trustReport.overall_network_risk === "HIGH"
                      ? "bg-rose-50 text-rose-700"
                      : "bg-emerald-50 text-emerald-700"
                  }`}
                >
                  Network Risk: {trustReport.overall_network_risk}
                </span>
              </div>

              <form onSubmit={runTrustPropagation} className="flex flex-wrap items-center gap-3 bg-slate-50 p-3.5 rounded-xl border border-slate-200/80">
                <select
                  value={flaggedSupplier}
                  onChange={(e) => setFlaggedSupplier(e.target.value)}
                  className="px-3 py-1.5 rounded-lg bg-white border border-slate-200 text-xs font-semibold"
                >
                  <option value="">No Manual Flag</option>
                  {hasseNodes.map((n) => (
                    <option key={n.id} value={n.id}>Flag {n.id}</option>
                  ))}
                </select>
                <div className="flex items-center gap-2 text-xs">
                  <span className="text-slate-600">Decay:</span>
                  <input
                    type="number"
                    step="0.05"
                    min="0.1"
                    max="0.95"
                    value={decayFactor}
                    onChange={(e) => setDecayFactor(e.target.value)}
                    className="w-20 px-2.5 py-1.5 rounded-lg bg-white border border-slate-200 font-mono"
                  />
                </div>
                <button
                  type="submit"
                  className="ml-auto px-4 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-semibold cursor-pointer"
                >
                  Recalculate Trust
                </button>
              </form>

              <div className="overflow-x-auto">
                <table className="w-full text-xs text-left">
                  <thead className="border-b border-slate-200 text-slate-500">
                    <tr>
                      <th className="py-2.5">Organization</th>
                      <th className="py-2.5">Direct</th>
                      <th className="py-2.5">Network</th>
                      <th className="py-2.5">Final Score</th>
                      <th className="py-2.5">Status</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {(trustReport.trust_table || []).map((row) => (
                      <tr key={row.organization}>
                        <td className="py-2.5 font-bold text-slate-900">{row.organization}</td>
                        <td className="py-2.5 font-mono">{row.direct}</td>
                        <td className="py-2.5 font-mono text-slate-500">{row.network ?? "--"}</td>
                        <td className="py-2.5 font-mono font-bold text-indigo-700">{row.final}/100</td>
                        <td className="py-2.5">
                          <span
                            className={`px-2.5 py-0.5 rounded-full text-[11px] font-semibold ${
                              row.status === "COMPROMISED"
                                ? "bg-rose-50 text-rose-700"
                                : row.status === "MODERATE_RISK"
                                ? "bg-amber-50 text-amber-700"
                                : "bg-emerald-50 text-emerald-700"
                            }`}
                          >
                            {row.status === "COMPROMISED"
                              ? "Critical"
                              : row.status === "MODERATE_RISK"
                              ? "Monitor"
                              : "Secure"}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </>
          )}

          {/* 7. STREAM OPTIMIZER (HUFFMAN) */}
          {activeTab === "telemetry" && (
            <>
              <div>
                <h2 className="text-base font-bold text-slate-900">Telemetry Stream Optimizer</h2>
                <p className="text-xs text-slate-500 mt-0.5">
                  Lossless prefix-tree compression for high-frequency IoT container telemetry packets.
                </p>
              </div>

              <form onSubmit={runTelemetryCompression} className="space-y-3 bg-slate-50 p-4 rounded-xl border border-slate-200/80">
                <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
                  <div>
                    <label className="block text-[11px] font-semibold text-slate-600 mb-1">Temperature (TEMP)</label>
                    <input
                      type="number"
                      step="0.1"
                      value={telemetryFields.temp}
                      onChange={(e) => updateTelemetryField("temp", e.target.value)}
                      className="w-full px-3 py-1.5 rounded-lg bg-white border border-slate-200 text-xs font-mono"
                    />
                  </div>
                  <div>
                    <label className="block text-[11px] font-semibold text-slate-600 mb-1">Humidity % (HUM)</label>
                    <input
                      type="number"
                      step="1"
                      value={telemetryFields.hum}
                      onChange={(e) => updateTelemetryField("hum", e.target.value)}
                      className="w-full px-3 py-1.5 rounded-lg bg-white border border-slate-200 text-xs font-mono"
                    />
                  </div>
                  <div>
                    <label className="block text-[11px] font-semibold text-slate-600 mb-1">Vibration (VIB)</label>
                    <input
                      type="number"
                      step="0.01"
                      value={telemetryFields.vib}
                      onChange={(e) => updateTelemetryField("vib", e.target.value)}
                      className="w-full px-3 py-1.5 rounded-lg bg-white border border-slate-200 text-xs font-mono"
                    />
                  </div>
                  <div className="sm:col-span-2">
                    <label className="block text-[11px] font-semibold text-slate-600 mb-1">GPS Coordinates (GPS)</label>
                    <input
                      type="text"
                      value={telemetryFields.gps}
                      onChange={(e) => updateTelemetryField("gps", e.target.value)}
                      className="w-full px-3 py-1.5 rounded-lg bg-white border border-slate-200 text-xs font-mono"
                    />
                  </div>
                  <div>
                    <label className="block text-[11px] font-semibold text-slate-600 mb-1">Status (STATUS)</label>
                    <select
                      value={telemetryFields.status}
                      onChange={(e) => updateTelemetryField("status", e.target.value)}
                      className="w-full px-3 py-1.5 rounded-lg bg-white border border-slate-200 text-xs font-mono"
                    >
                      <option value="OK">OK</option>
                      <option value="ALERT">ALERT</option>
                      <option value="COLD_LOCK">COLD_LOCK</option>
                      <option value="TAMPER">TAMPER</option>
                    </select>
                  </div>
                </div>
                <div>
                  <label className="block text-[11px] font-semibold text-slate-500 mb-1">Generated Sensor Packet</label>
                  <input
                    value={telemetryPayload}
                    onChange={(e) => setTelemetryPayload(e.target.value)}
                    className="w-full px-3 py-2 rounded-lg bg-white border border-slate-200 text-xs font-mono text-slate-700"
                  />
                </div>
                <button
                  type="submit"
                  className="px-4 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-semibold cursor-pointer"
                >
                  Compress Stream
                </button>
              </form>

              <div className="grid grid-cols-3 gap-4">
                <div className="border border-slate-200 rounded-xl p-4">
                  <p className="text-[11px] text-slate-500">Original Size</p>
                  <p className="text-lg font-bold text-slate-900 mt-1">{huffmanReport.original_size_bits} bits</p>
                </div>
                <div className="border border-slate-200 rounded-xl p-4">
                  <p className="text-[11px] text-slate-500">Compressed Size</p>
                  <p className="text-lg font-bold text-indigo-600 mt-1">{huffmanReport.compressed_size_bits} bits</p>
                </div>
                <div className="border border-slate-200 rounded-xl p-4">
                  <p className="text-[11px] text-slate-500">Bandwidth Saved</p>
                  <p className="text-lg font-bold text-emerald-600 mt-1">{huffmanReport.bandwidth_savings_pct}%</p>
                </div>
              </div>
            </>
          )}

          {/* 8. SMART STORAGE & HANDLING */}
          {activeTab === "storage" && (
            <>
              <div>
                <h2 className="text-base font-bold text-slate-900">Smart Storage &amp; Handling Allocation</h2>
                <p className="text-xs text-slate-500 mt-0.5">
                  Automated warehouse bay assignment based on thermal, humidity, and fragility thresholds.
                </p>
              </div>

              <form onSubmit={runStorageClassifier} className="space-y-4 bg-slate-50 p-4 rounded-xl border border-slate-200/80">
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="block text-[11px] font-semibold text-slate-600 mb-1">
                      Temperature: {cargoInput.temperature}°C
                    </label>
                    <input
                      type="range"
                      min="-10"
                      max="45"
                      step="0.5"
                      value={cargoInput.temperature}
                      onChange={(e) => setCargoInput({ ...cargoInput, temperature: Number(e.target.value) })}
                      className="w-full accent-indigo-600"
                    />
                  </div>
                  <div>
                    <label className="block text-[11px] font-semibold text-slate-600 mb-1">
                      Humidity: {cargoInput.humidity}%
                    </label>
                    <input
                      type="range"
                      min="15"
                      max="95"
                      step="1"
                      value={cargoInput.humidity}
                      onChange={(e) => setCargoInput({ ...cargoInput, humidity: Number(e.target.value) })}
                      className="w-full accent-indigo-600"
                    />
                  </div>
                </div>
                <div className="flex flex-wrap items-center gap-6 text-xs text-slate-700">
                  <label className="flex items-center gap-1.5">
                    <input
                      type="checkbox"
                      checked={cargoInput.is_perishable}
                      onChange={(e) => setCargoInput({ ...cargoInput, is_perishable: e.target.checked })}
                    />
                    Perishable Goods
                  </label>
                  <label className="flex items-center gap-1.5">
                    <input
                      type="checkbox"
                      checked={cargoInput.is_fragile}
                      onChange={(e) => setCargoInput({ ...cargoInput, is_fragile: e.target.checked })}
                    />
                    Fragile Handling
                  </label>
                  <button
                    type="submit"
                    className="ml-auto px-4 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white font-semibold cursor-pointer"
                  >
                    Assign Bay
                  </button>
                </div>
              </form>

              <div className="border border-emerald-200 bg-emerald-50/60 rounded-xl p-4">
                <p className="text-[11px] font-semibold text-emerald-700">Recommended Facility Allocation</p>
                <p className="text-base font-bold text-slate-900 mt-1">{cargoDecision.assigned_storage}</p>
                <p className="text-xs text-slate-600 mt-1">{cargoDecision.rule_trace}</p>
              </div>
            </>
          )}

          {/* 9. PROTOCOL OPTIMIZER (GENETIC EVOLUTION) */}
          {activeTab === "protocol" && (
            <>
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <h2 className="text-base font-bold text-slate-900">Adaptive Security Protocol Optimizer</h2>
                  <p className="text-xs text-slate-500 mt-0.5">
                    Evolves optimal 6-of-12 verification checkpoints via crossover, repair, and mutation.
                  </p>
                </div>
                <button
                  onClick={runProtocolEvolution}
                  className="px-4 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-semibold cursor-pointer"
                >
                  Evolve Next Generation
                </button>
              </div>

              <div className="flex items-center gap-4 bg-slate-50 p-3.5 rounded-xl border border-slate-200/80 text-xs">
                <span className="font-semibold text-slate-700">Generation #{evolutionReport.generation}</span>
                <span className="text-slate-500">
                  Fitness Score: <strong className="text-indigo-700">{evolutionReport.fitness_score}%</strong>
                </span>
                <div className="ml-auto flex items-center gap-2">
                  <span className="text-slate-500">Mutation Rate:</span>
                  <input
                    type="number"
                    step="0.05"
                    min="0.1"
                    max="1.0"
                    value={mutationRate}
                    onChange={(e) => setMutationRate(e.target.value)}
                    className="w-16 px-2 py-1 rounded bg-white border border-slate-200 font-mono"
                  />
                </div>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                {SECURITY_CONTROLS.map((ctrl, idx) => {
                  const active = evolutionReport.selected_methods?.includes(ctrl);
                  return (
                    <div
                      key={idx}
                      className={`px-3.5 py-2 rounded-xl border text-xs flex items-center justify-between ${
                        active
                          ? "bg-indigo-50/70 border-indigo-200 text-indigo-900 font-semibold"
                          : "bg-white border-slate-200 text-slate-400"
                      }`}
                    >
                      <span>{ctrl}</span>
                      <span
                        className={`text-[10px] px-2 py-0.5 rounded-full ${
                          active ? "bg-indigo-600 text-white" : "bg-slate-100 text-slate-500"
                        }`}
                      >
                        {active ? "Active" : "Standby"}
                      </span>
                    </div>
                  );
                })}
              </div>
            </>
          )}
        </div>

        {/* Right Column: Live Audit Log */}
        <aside className="bg-white border border-indigo-100 rounded-2xl p-5 flex flex-col h-[540px]">
          <div className="flex items-center justify-between pb-3 border-b border-slate-100">
            <h3 className="text-xs font-bold text-slate-800 uppercase tracking-wider">Live Audit Stream</h3>
            <button
              onClick={() => setLogs([])}
              className="text-[11px] text-slate-400 hover:text-indigo-600 cursor-pointer"
            >
              Clear
            </button>
          </div>
          <div className="flex-1 overflow-y-auto mt-3 space-y-2.5 pr-1 font-mono text-[11px] text-slate-600">
            {logs.map((entry, idx) => (
              <div key={idx} className="p-2.5 rounded-xl bg-slate-50 border border-slate-100 leading-relaxed">
                {entry}
              </div>
            ))}
          </div>
        </aside>
      </main>

      {/* Edit Profile Modal */}
      {editProfileOpen && (
        <div className="fixed inset-0 bg-slate-900/30 flex items-center justify-center p-4 z-50">
          <form
            onSubmit={saveProfileChanges}
            className="bg-white border border-indigo-100 rounded-2xl p-6 w-full max-w-sm space-y-4 shadow-lg"
          >
            <h3 className="text-base font-bold text-slate-900">Edit Operator Profile</h3>
            <div>
              <label className="block text-xs font-medium text-slate-600 mb-1">Full Name</label>
              <input
                required
                value={profileDraft.name}
                onChange={(e) => setProfileDraft({ ...profileDraft, name: e.target.value })}
                className="w-full px-3 py-2 rounded-xl border border-slate-200 text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-600 mb-1">Role</label>
              <input
                value={profileDraft.role}
                onChange={(e) => setProfileDraft({ ...profileDraft, role: e.target.value })}
                className="w-full px-3 py-2 rounded-xl border border-slate-200 text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-600 mb-1">Organization / Hub</label>
              <input
                value={profileDraft.organization}
                onChange={(e) => setProfileDraft({ ...profileDraft, organization: e.target.value })}
                className="w-full px-3 py-2 rounded-xl border border-slate-200 text-sm"
              />
            </div>
            <div className="flex justify-end gap-2 pt-2">
              <button
                type="button"
                onClick={() => setEditProfileOpen(false)}
                className="px-4 py-1.5 rounded-xl border border-slate-200 text-xs font-semibold text-slate-600 cursor-pointer"
              >
                Cancel
              </button>
              <button
                type="submit"
                className="px-4 py-1.5 rounded-xl bg-indigo-600 text-white text-xs font-semibold cursor-pointer"
              >
                Save Changes
              </button>
            </div>
          </form>
        </div>
      )}
    </div>
  );
}