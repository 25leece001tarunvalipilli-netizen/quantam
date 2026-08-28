/**
 * Quantum ML Studio & AI Circuit Optimizer - Client Application Controller
 * Handles CodeMirror editor, API communication, Visual QML, AI Circuit Optimizer, and Plotly 3D Bloch Spheres.
 */

document.addEventListener("DOMContentLoaded", () => {
    // Initialize Lucide Icons
    lucide.createIcons();

    // Application State
    const state = {
        editor: null,
        examples: [],
        benchmarks: [],
        currentExampleId: "vqc_adhoc",
        originalCode: "",
        isExecuting: false,
        isTraining: false,
        isOptimizing: false,
        probsChart: null,
        lastOptQasm: ""
    };

    // DOM Elements
    const elements = {
        navTabs: document.querySelectorAll(".nav-tab"),
        tabPanes: document.querySelectorAll(".tab-pane"),
        backendStatus: document.getElementById("backend-status"),
        qiskitVersionTag: document.getElementById("qiskit-version-tag"),
        templateList: document.getElementById("template-list"),
        exampleCountBadge: document.getElementById("example-count-badge"),
        currentScriptTitle: document.getElementById("current-script-title"),
        btnRunCode: document.getElementById("btn-run-code"),
        btnResetCode: document.getElementById("btn-reset-code"),
        btnCopyCode: document.getElementById("btn-copy-code"),
        btnClearOutput: document.getElementById("btn-clear-output"),
        consoleOutput: document.getElementById("console-output"),
        execTimerLabel: document.getElementById("exec-timer-label"),
        plotsContainer: document.getElementById("plots-container"),
        plotCountBadge: document.getElementById("plot-count-badge"),
        outputTabs: document.querySelectorAll(".output-tab"),
        outputContents: document.querySelectorAll(".output-content"),

        // AI Circuit Optimizer Elements
        optimizerForm: document.getElementById("optimizer-form"),
        benchmarkSelect: document.getElementById("benchmark-select"),
        btnToggleQasm: document.getElementById("btn-toggle-qasm"),
        customQasmWrapper: document.getElementById("custom-qasm-wrapper"),
        customQasmInput: document.getElementById("custom-qasm-input"),
        btnRunOptimization: document.getElementById("btn-run-optimization"),
        redundancyLogList: document.getElementById("redundancy-log-list"),
        optMetricGates: document.getElementById("opt-metric-gates"),
        optMetricDepth: document.getElementById("opt-metric-depth"),
        optMetricCx: document.getElementById("opt-metric-cx"),
        optMetricFidelity: document.getElementById("opt-metric-fidelity"),
        optMetricGain: document.getElementById("opt-metric-gain"),
        origCircuitImageBox: document.getElementById("orig-circuit-image-box"),
        optCircuitImageBox: document.getElementById("opt-circuit-image-box"),
        origStatsBadge: document.getElementById("orig-stats-badge"),
        optStatsBadge: document.getElementById("opt-stats-badge"),
        optQasmPreview: document.getElementById("opt-qasm-preview"),
        btnCopyOptQasm: document.getElementById("btn-copy-opt-qasm"),

        // Visual QML Elements
        visualQMLForm: document.getElementById("visual-qml-form"),
        btnTrainQML: document.getElementById("btn-train-qml"),
        ansatzSection: document.getElementById("ansatz-section"),
        optimizerGroup: document.getElementById("optimizer-group"),
        maxiterGroup: document.getElementById("maxiter-group"),
        metricTestAcc: document.getElementById("metric-test-acc"),
        metricTrainAcc: document.getElementById("metric-train-acc"),
        metricQubits: document.getElementById("metric-qubits"),
        metricWeights: document.getElementById("metric-weights"),
        metricTime: document.getElementById("metric-time"),
        qmlPlotDisplay: document.getElementById("qml-plot-display"),
        featureMapPreview: document.getElementById("feature-map-preview"),
        ansatzPreview: document.getElementById("ansatz-preview"),
        ansatzPreviewBox: document.getElementById("ansatz-preview-box"),

        // Circuit Lab Elements
        circuitPresetSelect: document.getElementById("circuit-preset-select"),
        btnAnalyzeCircuit: document.getElementById("btn-analyze-circuit"),
        statQubits: document.getElementById("stat-qubits"),
        statDepth: document.getElementById("stat-depth"),
        statGates: document.getElementById("stat-gates"),
        circuitImageContainer: document.getElementById("circuit-image-container"),
        cTabs: document.querySelectorAll(".c-tab"),
        cTabContents: document.querySelectorAll(".c-tab-content"),
        blochSpheresContainer: document.getElementById("bloch-spheres-container")
    };

    // Initialize CodeMirror Editor
    const initEditor = () => {
        const textarea = document.getElementById("code-editor");
        if (textarea) {
            state.editor = CodeMirror.fromTextArea(textarea, {
                mode: "python",
                theme: "material-ocean",
                lineNumbers: true,
                lineWrapping: false,
                indentUnit: 4,
                smartIndent: true,
                matchBrackets: true,
                autoCloseBrackets: true,
                extraKeys: {
                    "Ctrl-Enter": () => runCode(),
                    "Cmd-Enter": () => runCode(),
                    "Tab": (cm) => cm.replaceSelection("    ", "end")
                }
            });
        }
    };

    // Tab Navigation Switcher
    const setupNavigation = () => {
        elements.navTabs.forEach(tab => {
            tab.addEventListener("click", () => {
                const targetId = tab.getAttribute("data-tab");
                elements.navTabs.forEach(t => t.classList.remove("active"));
                elements.tabPanes.forEach(p => p.classList.remove("active"));

                tab.classList.add("active");
                const targetPane = document.getElementById(targetId);
                if (targetPane) {
                    targetPane.classList.add("active");
                }

                // Refresh editor layout if IDE active
                if (targetId === "ide-tab" && state.editor) {
                    setTimeout(() => state.editor.refresh(), 50);
                }
                // Refresh circuit if Circuit Lab opened
                if (targetId === "circuit-lab-tab") {
                    analyzeCurrentCircuit();
                }
            });
        });

        // Output Tabs (Console vs Plots)
        elements.outputTabs.forEach(tab => {
            tab.addEventListener("click", () => {
                const targetId = tab.getAttribute("data-output-target");
                elements.outputTabs.forEach(t => t.classList.remove("active"));
                elements.outputContents.forEach(c => c.classList.remove("active"));

                tab.classList.add("active");
                const target = document.getElementById(targetId);
                if (target) target.classList.add("active");
            });
        });

        // Circuit Display Tabs
        elements.cTabs.forEach(tab => {
            tab.addEventListener("click", () => {
                const targetId = tab.getAttribute("data-target");
                elements.cTabs.forEach(t => t.classList.remove("active"));
                elements.cTabContents.forEach(c => c.classList.remove("active"));

                tab.classList.add("active");
                const target = document.getElementById(targetId);
                if (target) target.classList.add("active");
            });
        });
    };

    // Fetch Health and System Information
    const checkBackendHealth = async () => {
        try {
            const res = await fetch("/api/health");
            if (res.ok) {
                const data = await res.json();
                elements.backendStatus.classList.remove("error");
                elements.backendStatus.querySelector(".status-text").textContent = `Python ${data.python_version} Ready`;
                elements.qiskitVersionTag.innerHTML = `<i data-lucide="atom"></i> Qiskit ${data.qiskit_version}`;
                lucide.createIcons();
            }
        } catch (err) {
            elements.backendStatus.classList.add("error");
            elements.backendStatus.querySelector(".status-text").textContent = "Backend Offline";
        }
    };

    // ================= 1. AI CIRCUIT OPTIMIZER CONTROLLER =================
    const loadBenchmarks = async () => {
        try {
            const res = await fetch("/api/optimizer/benchmarks");
            if (res.ok) {
                const data = await res.json();
                state.benchmarks = data.benchmarks;
                renderBenchmarksDropdown(data.benchmarks);
            }
        } catch (err) {
            console.error("Failed to load benchmarks:", err);
        }
    };

    const renderBenchmarksDropdown = (benchmarks) => {
        if (!elements.benchmarkSelect) return;
        elements.benchmarkSelect.innerHTML = "";
        benchmarks.forEach(b => {
            const opt = document.createElement("option");
            opt.value = b.id;
            opt.textContent = `${b.name} (${b.qubits}Q)`;
            elements.benchmarkSelect.appendChild(opt);
        });
    };

    if (elements.btnToggleQasm) {
        elements.btnToggleQasm.addEventListener("click", () => {
            const isHidden = elements.customQasmWrapper.style.display === "none";
            elements.customQasmWrapper.style.display = isHidden ? "block" : "none";
            elements.btnToggleQasm.textContent = isHidden ? "Hide Custom QASM" : "Toggle Custom QASM";
        });
    }

    if (elements.optimizerForm) {
        elements.optimizerForm.addEventListener("submit", async (e) => {
            e.preventDefault();
            if (state.isOptimizing) return;

            state.isOptimizing = true;
            elements.btnRunOptimization.disabled = true;
            elements.btnRunOptimization.innerHTML = `<i data-lucide="loader-2" class="spin"></i> Optimizing Circuit...`;
            lucide.createIcons();

            const benchmarkId = elements.benchmarkSelect.value;
            const customQasm = elements.customQasmInput.value.trim();
            const optLevel = parseInt(document.querySelector('input[name="opt_level"]:checked').value, 10);

            try {
                const res = await fetch("/api/optimizer/optimize", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({
                        benchmark_id: benchmarkId,
                        custom_qasm: customQasm || null,
                        optimization_level: optLevel
                    })
                });

                const data = await res.json();
                if (data.success) {
                    // 1. Update KPI Banner
                    elements.optMetricGates.textContent = `-${data.metrics.gate_reduction_pct}% (${data.metrics.delta_gates})`;
                    elements.optMetricDepth.textContent = `-${data.metrics.depth_reduction_pct}% (${data.metrics.delta_depth})`;
                    elements.optMetricCx.textContent = `-${data.metrics.cx_reduction_pct}% (${data.metrics.delta_cx})`;
                    elements.optMetricFidelity.textContent = `${(data.metrics.state_fidelity * 100).toFixed(3)}%`;
                    elements.optMetricGain.textContent = `+${data.hardware_telemetry.fidelity_gain_pct}% (${data.hardware_telemetry.speedup_factor})`;

                    // 2. Render Circuit Diagrams
                    if (data.original_circuit.diagram_image) {
                        elements.origCircuitImageBox.innerHTML = `<img src="data:image/png;base64,${data.original_circuit.diagram_image}" alt="Original Circuit" />`;
                    } else {
                        elements.origCircuitImageBox.innerHTML = `<pre class="circuit-text">${data.original_circuit.text_diagram}</pre>`;
                    }
                    elements.origStatsBadge.textContent = `Depth: ${data.original_circuit.stats.depth} | Gates: ${data.original_circuit.stats.total_gates} | CX: ${data.original_circuit.stats.cx_gates}`;

                    if (data.optimized_circuit.diagram_image) {
                        elements.optCircuitImageBox.innerHTML = `<img src="data:image/png;base64,${data.optimized_circuit.diagram_image}" alt="Optimized Circuit" />`;
                    } else {
                        elements.optCircuitImageBox.innerHTML = `<pre class="circuit-text">${data.optimized_circuit.text_diagram}</pre>`;
                    }
                    elements.optStatsBadge.textContent = `Depth: ${data.optimized_circuit.stats.depth} | Gates: ${data.optimized_circuit.stats.total_gates} | CX: ${data.optimized_circuit.stats.cx_gates}`;

                    // 3. Render AI Redundancy Log
                    elements.redundancyLogList.innerHTML = "";
                    const logs = data.redundancy_log || [];
                    if (logs.length > 0) {
                        logs.forEach(logItem => {
                            const itemEl = document.createElement("div");
                            itemEl.className = "log-item";
                            itemEl.innerHTML = `
                                <div class="log-item-top">
                                    <span class="log-tag">${logItem.type}</span>
                                    <span class="log-gates">${logItem.gates}</span>
                                </div>
                                <div class="log-action">${logItem.qubits}: ${logItem.action}</div>
                            `;
                            elements.redundancyLogList.appendChild(itemEl);
                        });
                    } else {
                        elements.redundancyLogList.innerHTML = `<div class="empty-log">No redundant patterns detected.</div>`;
                    }

                    // 4. Update QASM Export
                    state.lastOptQasm = data.optimized_circuit.qasm;
                    elements.optQasmPreview.textContent = data.optimized_circuit.qasm || "--";

                } else {
                    alert("Optimization error: " + (data.error || "Unknown error"));
                }
            } catch (err) {
                alert("Network error running optimizer: " + err.message);
            } finally {
                state.isOptimizing = false;
                elements.btnRunOptimization.disabled = false;
                elements.btnRunOptimization.innerHTML = `<i data-lucide="zap"></i> Run AI Circuit Optimization`;
                lucide.createIcons();
            }
        });
    }

    if (elements.btnCopyOptQasm) {
        elements.btnCopyOptQasm.addEventListener("click", () => {
            if (state.lastOptQasm) {
                navigator.clipboard.writeText(state.lastOptQasm).then(() => {
                    elements.btnCopyOptQasm.innerHTML = `<i data-lucide="check"></i> Copied!`;
                    lucide.createIcons();
                    setTimeout(() => {
                        elements.btnCopyOptQasm.innerHTML = `<i data-lucide="copy"></i> Copy QASM`;
                        lucide.createIcons();
                    }, 2000);
                });
            }
        });
    }

    // ================= 2. QUANTUM IDE & CODE RUNNER =================
    const loadExamples = async () => {
        try {
            const res = await fetch("/api/examples");
            const data = await res.json();
            state.examples = data.examples;
            elements.exampleCountBadge.textContent = data.examples.length;
            renderTemplateList(data.examples);

            if (data.examples.length > 0) {
                selectExample(data.examples[0].id);
            }
        } catch (err) {
            elements.templateList.innerHTML = `<div class="template-error">Failed to load templates: ${err.message}</div>`;
        }
    };

    const renderTemplateList = (examples) => {
        elements.templateList.innerHTML = "";
        examples.forEach(ex => {
            const item = document.createElement("div");
            item.className = `template-item ${ex.id === state.currentExampleId ? 'active' : ''}`;
            item.setAttribute("data-id", ex.id);
            item.innerHTML = `
                <div class="template-top">
                    <span class="template-title">${ex.title}</span>
                    <span class="template-badge">${ex.badge}</span>
                </div>
                <p class="template-desc">${ex.description}</p>
            `;
            item.addEventListener("click", () => selectExample(ex.id));
            elements.templateList.appendChild(item);
        });
    };

    const selectExample = async (exampleId) => {
        state.currentExampleId = exampleId;
        document.querySelectorAll(".template-item").forEach(item => {
            if (item.getAttribute("data-id") === exampleId) {
                item.classList.add("active");
            } else {
                item.classList.remove("active");
            }
        });

        try {
            const res = await fetch(`/api/examples/${exampleId}`);
            const data = await res.json();
            elements.currentScriptTitle.textContent = data.title;
            state.originalCode = data.code;
            state.editor.setValue(data.code);
            state.editor.clearHistory();
        } catch (err) {
            console.error("Error loading example details:", err);
        }
    };

    const runCode = async () => {
        if (state.isExecuting) return;
        const code = state.editor.getValue();
        if (!code.trim()) return;

        state.isExecuting = true;
        elements.btnRunCode.disabled = true;
        elements.btnRunCode.innerHTML = `<i data-lucide="loader-2" class="spin"></i> Running...`;
        elements.execTimerLabel.innerHTML = `<i data-lucide="clock"></i> <span>Executing...</span>`;
        elements.consoleOutput.textContent = ">>> Running quantum simulation on Python 3.11 Qiskit engine...\n";
        lucide.createIcons();

        const startTime = performance.now();

        try {
            const res = await fetch("/api/run-code", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ code: code, timeout: 60 })
            });

            const result = await res.json();
            const elapsed = Math.round(performance.now() - startTime);

            elements.execTimerLabel.innerHTML = `<i data-lucide="check-circle"></i> <span>${result.execution_time_ms || elapsed} ms</span>`;

            let outputText = "";
            if (result.stdout) outputText += result.stdout + "\n";
            if (result.stderr) outputText += "\n[Error Output]:\n" + result.stderr + "\n";
            if (!result.stdout && !result.stderr) outputText += "Program completed with no terminal output.\n";

            elements.consoleOutput.textContent = outputText;

            // Handle Generated Figures
            elements.plotsContainer.innerHTML = "";
            const figures = result.figures || [];
            elements.plotCountBadge.textContent = figures.length;

            if (figures.length > 0) {
                figures.forEach((figB64, idx) => {
                    const card = document.createElement("div");
                    card.className = "plot-card";
                    card.innerHTML = `
                        <img src="data:image/png;base64,${figB64}" alt="Quantum Figure ${idx + 1}" />
                    `;
                    elements.plotsContainer.appendChild(card);
                });

                const plotsTab = document.querySelector('[data-output-target="plots-view"]');
                if (plotsTab) plotsTab.click();
            } else {
                elements.plotsContainer.innerHTML = `
                    <div class="empty-plots-state">
                        <i data-lucide="bar-chart-2"></i>
                        <p>Execution complete. No matplotlib figures were generated.</p>
                    </div>
                `;
            }

        } catch (err) {
            elements.consoleOutput.textContent += `\n[Network Error]: ${err.message}`;
            elements.execTimerLabel.innerHTML = `<i data-lucide="alert-circle"></i> <span>Failed</span>`;
        } finally {
            state.isExecuting = false;
            elements.btnRunCode.disabled = false;
            elements.btnRunCode.innerHTML = `<i data-lucide="play"></i> Run Code <span class="key-hint">Ctrl+Enter</span>`;
            lucide.createIcons();
        }
    };

    elements.btnRunCode.addEventListener("click", runCode);
    elements.btnResetCode.addEventListener("click", () => {
        if (state.originalCode) {
            state.editor.setValue(state.originalCode);
        }
    });
    elements.btnCopyCode.addEventListener("click", () => {
        const code = state.editor.getValue();
        navigator.clipboard.writeText(code).then(() => {
            elements.btnCopyCode.innerHTML = `<i data-lucide="check"></i> Copied!`;
            lucide.createIcons();
            setTimeout(() => {
                elements.btnCopyCode.innerHTML = `<i data-lucide="copy"></i> Copy`;
                lucide.createIcons();
            }, 2000);
        });
    });
    elements.btnClearOutput.addEventListener("click", () => {
        elements.consoleOutput.textContent = "";
        elements.plotsContainer.innerHTML = `
            <div class="empty-plots-state">
                <i data-lucide="bar-chart-2"></i>
                <p>No plots generated yet.</p>
            </div>
        `;
        elements.plotCountBadge.textContent = "0";
    });

    // ================= 3. VISUAL QML STUDIO CONTROLLER =================
    document.querySelectorAll('input[name="model_type"]').forEach(radio => {
        radio.addEventListener("change", (e) => {
            const isQSVC = (e.target.value === "qsvc");
            if (isQSVC) {
                elements.ansatzSection.style.display = "none";
                elements.optimizerGroup.style.display = "none";
                elements.maxiterGroup.style.display = "none";
                elements.ansatzPreviewBox.style.display = "none";
            } else {
                elements.ansatzSection.style.display = "block";
                elements.optimizerGroup.style.display = "block";
                elements.maxiterGroup.style.display = "block";
                elements.ansatzPreviewBox.style.display = "block";
            }
        });
    });

    elements.visualQMLForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        if (state.isTraining) return;

        state.isTraining = true;
        elements.btnTrainQML.disabled = true;
        elements.btnTrainQML.innerHTML = `<i data-lucide="loader-2" class="spin"></i> Training Model...`;
        lucide.createIcons();

        const modelType = document.querySelector('input[name="model_type"]:checked').value;
        const payload = {
            model_type: modelType,
            dataset: document.getElementById("dataset-select").value,
            feature_map: document.getElementById("feature-map-select").value,
            feature_map_reps: parseInt(document.getElementById("fm-reps").value, 10),
            feature_map_entanglement: document.getElementById("fm-entanglement").value,
            ansatz: document.getElementById("ansatz-select").value,
            ansatz_reps: parseInt(document.getElementById("ansatz-reps").value, 10),
            ansatz_entanglement: document.getElementById("ansatz-entanglement").value,
            optimizer: document.getElementById("optimizer-select").value,
            maxiter: parseInt(document.getElementById("maxiter-input").value, 10),
            n_samples: parseInt(document.getElementById("samples-input").value, 10)
        };

        try {
            const res = await fetch("/api/qml/train", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload)
            });

            const data = await res.json();
            if (data.success) {
                elements.metricTestAcc.textContent = `${(data.test_accuracy * 100).toFixed(1)}%`;
                elements.metricTrainAcc.textContent = `${(data.train_accuracy * 100).toFixed(1)}%`;
                elements.metricQubits.textContent = data.num_qubits || "2";
                elements.metricWeights.textContent = data.num_weights || (modelType === "qsvc" ? "Kernel SVM" : "--");
                elements.metricTime.textContent = `${data.execution_time_ms} ms`;

                if (data.plot) {
                    elements.qmlPlotDisplay.innerHTML = `<img src="data:image/png;base64,${data.plot}" alt="Training Visual Results" />`;
                }

                if (data.feature_map_circuit) {
                    elements.featureMapPreview.textContent = data.feature_map_circuit;
                }
                if (data.ansatz_circuit) {
                    elements.ansatzPreview.textContent = data.ansatz_circuit;
                }
            } else {
                elements.qmlPlotDisplay.innerHTML = `
                    <div class="empty-state">
                        <i data-lucide="alert-circle" style="color: #f43f5e"></i>
                        <p>Training Error: ${data.error || "Unknown failure"}</p>
                    </div>
                `;
            }
        } catch (err) {
            elements.qmlPlotDisplay.innerHTML = `
                <div class="empty-state">
                    <i data-lucide="alert-circle" style="color: #f43f5e"></i>
                    <p>Network failure: ${err.message}</p>
                </div>
            `;
        } finally {
            state.isTraining = false;
            elements.btnTrainQML.disabled = false;
            elements.btnTrainQML.innerHTML = `<i data-lucide="zap"></i> Train Quantum Model`;
            lucide.createIcons();
        }
    });

    // ================= 4. CIRCUIT & BLOCH LAB =================
    const analyzeCurrentCircuit = async () => {
        const preset = elements.circuitPresetSelect.value;
        try {
            elements.circuitImageContainer.innerHTML = `<div class="empty-state"><i data-lucide="loader-2" class="spin"></i><p>Simulating Quantum Circuit...</p></div>`;
            lucide.createIcons();

            const res = await fetch("/api/circuit/analyze", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ circuit_type: preset })
            });
            const data = await res.json();

            if (data.success) {
                elements.statQubits.textContent = data.num_qubits;
                elements.statDepth.textContent = data.circuit_depth;
                elements.statGates.textContent = data.num_gates;

                if (data.circuit_image) {
                    elements.circuitImageContainer.innerHTML = `<img src="data:image/png;base64,${data.circuit_image}" alt="Circuit Diagram" />`;
                }

                renderProbabilitiesChart(data.probabilities);
                renderBlochSpheres(data.bloch_vectors);
            }
        } catch (err) {
            elements.circuitImageContainer.innerHTML = `<div class="empty-state"><p>Analysis error: ${err.message}</p></div>`;
        }
    };

    elements.btnAnalyzeCircuit.addEventListener("click", analyzeCurrentCircuit);
    elements.circuitPresetSelect.addEventListener("change", analyzeCurrentCircuit);

    const renderProbabilitiesChart = (probs) => {
        const ctx = document.getElementById("probsChart").getContext("2d");
        const labels = Object.keys(probs);
        const values = Object.values(probs);

        if (state.probsChart) {
            state.probsChart.destroy();
        }

        state.probsChart = new Chart(ctx, {
            type: "bar",
            data: {
                labels: labels,
                datasets: [{
                    label: "Measurement Probability",
                    data: values,
                    backgroundColor: "rgba(0, 242, 254, 0.7)",
                    borderColor: "#00f2fe",
                    borderWidth: 2,
                    borderRadius: 6
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false }
                },
                scales: {
                    x: {
                        ticks: { color: "#94a3b8" },
                        grid: { color: "rgba(255,255,255,0.05)" }
                    },
                    y: {
                        min: 0,
                        max: 1.0,
                        ticks: { color: "#94a3b8" },
                        grid: { color: "rgba(255,255,255,0.05)" }
                    }
                }
            }
        });
    };

    const renderBlochSpheres = (blochVectors) => {
        elements.blochSpheresContainer.innerHTML = "";
        blochVectors.forEach(bv => {
            const card = document.createElement("div");
            card.className = "bloch-card";
            const divId = `bloch-plot-qubit-${bv.qubit}`;
            card.innerHTML = `
                <h4>Qubit |q_${bv.qubit}⟩ State</h4>
                <div id="${divId}" style="width: 320px; height: 320px;"></div>
                <div style="font-size: 0.78rem; color: #94a3b8; margin-top: 6px;">
                    ⟨X⟩: ${bv.x} | ⟨Y⟩: ${bv.y} | ⟨Z⟩: ${bv.z}
                </div>
            `;
            elements.blochSpheresContainer.appendChild(card);

            const u = Array.from({ length: 24 }, (_, i) => (i * 2 * Math.PI) / 23);
            const v = Array.from({ length: 24 }, (_, i) => (i * Math.PI) / 23);
            const sphereX = [], sphereY = [], sphereZ = [];

            for (let i = 0; i < v.length; i++) {
                const rowX = [], rowY = [], rowZ = [];
                for (let j = 0; j < u.length; j++) {
                    rowX.push(Math.sin(v[i]) * Math.cos(u[j]));
                    rowY.push(Math.sin(v[i]) * Math.sin(u[j]));
                    rowZ.push(Math.cos(v[i]));
                }
                sphereX.push(rowX);
                sphereY.push(rowY);
                sphereZ.push(rowZ);
            }

            const sphereData = {
                type: "surface",
                x: sphereX,
                y: sphereY,
                z: sphereZ,
                opacity: 0.12,
                colorscale: [[0, "#00f2fe"], [1, "#8b5cf6"]],
                showscale: false
            };

            const vectorData = {
                type: "scatter3d",
                mode: "lines+markers",
                x: [0, bv.x],
                y: [0, bv.y],
                z: [0, bv.z],
                line: { color: "#ff007f", width: 8 },
                marker: { size: [0, 6], color: "#ff007f" }
            };

            const layout = {
                paper_bgcolor: "transparent",
                plot_bgcolor: "transparent",
                margin: { l: 0, r: 0, b: 0, t: 0 },
                scene: {
                    xaxis: { title: "X", color: "#94a3b8", range: [-1.2, 1.2], showbackground: false },
                    yaxis: { title: "Y", color: "#94a3b8", range: [-1.2, 1.2], showbackground: false },
                    zaxis: { title: "Z", color: "#94a3b8", range: [-1.2, 1.2], showbackground: false },
                    camera: { eye: { x: 1.5, y: 1.5, z: 1.2 } }
                }
            };

            Plotly.newPlot(divId, [sphereData, vectorData], layout, { displayModeBar: false });
        });
    };

    // Spin CSS
    const style = document.createElement("style");
    style.textContent = `
        .spin { animation: spin 1s linear infinite; }
        @keyframes spin { 100% { transform: rotate(360deg); } }
    `;
    document.head.appendChild(style);

    // Initializations
    initEditor();
    setupNavigation();
    checkBackendHealth();
    loadBenchmarks();
    loadExamples();

    // Auto-trigger default benchmark optimization for initial display
    setTimeout(() => {
        if (elements.btnRunOptimization) {
            elements.btnRunOptimization.click();
        }
    }, 400);
});
