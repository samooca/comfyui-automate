import { app } from "../../scripts/app.js";

const CONTROLLER_CLASS = "IvenWorkflowGroupController";
const NEVER_MODE = 2;
const DISPLAY_NAME = "WebChicken GroupManager V1";
const LEGACY_TITLES = new Set(["Iven • Gerenciador de Grupos", "Iven Workflow Group Controller"]);
const DEFAULT_NODE_SIZE = [400, 500];

function ensureNodeSize(node) {
    const width = Math.max(Number(node.size?.[0]) || 0, DEFAULT_NODE_SIZE[0]);
    const height = Math.max(Number(node.size?.[1]) || 0, DEFAULT_NODE_SIZE[1]);
    if (node.size?.[0] !== width || node.size?.[1] !== height) {
        node.setSize([width, height]);
    }
}

const TARGETS = [
    { key: "multi_reference", label: "MULTI REFERENCE", aliases: ["MULTI REFERENCE", "MULTI REF"] },
    { key: "camera_control", label: "CAMERA CONTROL", aliases: ["CAMERA CONTROL", "CAMERA"] },
    { key: "lora_lab", label: "LORA LAB", aliases: ["LORA LAB", "LORA"] },
    { key: "multi_angle", label: "MULTI ANGLE", aliases: ["MULTI ANGLE", "MULTI-ANGLE"] },
    { key: "inpaint_outpaint", label: "INPAINT OUTPAINT", aliases: ["INPAINT OUTPAINT", "INPAINT/OUTPAINT"] },
    { key: "upscale", label: "UPSCALE", aliases: ["UPSCALE", "UPSCALER"] },
];

function normalizeName(value) {
    return String(value ?? "")
        .normalize("NFD")
        .replace(/[\u0300-\u036f]/g, "")
        .toUpperCase()
        .replace(/[^A-Z0-9]+/g, " ")
        .trim();
}

function graphGroups() {
    const graph = app.graph;
    if (!graph) return [];
    if (Array.isArray(graph._groups)) return graph._groups;
    if (Array.isArray(graph.groups)) return graph.groups;
    return [];
}

function groupTitle(group) {
    return group?.title ?? group?.name ?? "";
}

function nodesInside(group) {
    group?.recomputeInsideNodes?.();
    if (Array.isArray(group?._nodes)) return group._nodes;
    if (Array.isArray(group?.nodes)) return group.nodes;
    return [];
}

function targetForGroup(group) {
    const title = normalizeName(groupTitle(group));
    return TARGETS.find((target) =>
        target.aliases.some((alias) => normalizeName(alias) === title)
    );
}

function groupDescriptors() {
    const occurrences = new Map();
    return graphGroups().map((group, index) => {
        const label = String(groupTitle(group)).trim() || `GRUPO ${index + 1}`;
        const normalized = normalizeName(label) || `GRUPO ${index + 1}`;
        const occurrence = (occurrences.get(normalized) ?? 0) + 1;
        occurrences.set(normalized, occurrence);
        return {
            group,
            label,
            key: `${normalized}::${occurrence}`,
            fixedTarget: targetForGroup(group),
        };
    });
}

function ensureStore(controller) {
    controller.properties ??= {};
    controller.properties.iven_group_controller ??= {
        version: 2,
        original_modes: {},
        group_states: {},
        last_status: "Aguardando aplicação.",
    };
    const store = controller.properties.iven_group_controller;
    store.version = 2;
    store.original_modes ??= {};
    store.group_states ??= {};
    return store;
}

function widgetValue(controller, key) {
    const widget = controller.widgets?.find((candidate) => candidate.name === key);
    return widget ? Boolean(widget.value) : true;
}

function setGraphDirty() {
    app.graph?.setDirtyCanvas?.(true, true);
    app.canvas?.setDirty?.(true, true);
}

function removeDynamicWidget(controller, widget) {
    const index = controller.widgets?.indexOf(widget) ?? -1;
    if (index >= 0) controller.widgets.splice(index, 1);
}

function ensureDomPanel(controller) {
    if (controller.__ivenDomPanel || typeof controller.addDOMWidget !== "function") {
        return controller.__ivenDomPanel;
    }

    const container = document.createElement("div");
    container.style.cssText = [
        "display:flex",
        "flex-direction:column",
        "gap:6px",
        "padding:8px",
        "border-radius:6px",
        "background:rgba(15,23,42,.72)",
        "color:#e5e7eb",
        "font:12px system-ui,sans-serif",
        "box-sizing:border-box",
        "width:100%",
    ].join(";");

    const refreshButton = document.createElement("button");
    refreshButton.type = "button";
    refreshButton.textContent = "ATUALIZAR GRUPOS";
    refreshButton.style.cssText = "padding:6px 8px;cursor:pointer;font-weight:700";
    refreshButton.addEventListener("click", () => refreshGroups(controller));

    const list = document.createElement("div");
    list.style.cssText = "display:flex;flex-direction:column;gap:4px";

    const status = document.createElement("div");
    status.style.cssText = "opacity:.8;line-height:1.3";

    container.append(refreshButton, list, status);
    controller.addDOMWidget("iven_group_panel", "iven_group_panel", container, {
        serialize: false,
        hideOnZoom: false,
        getValue: () => ensureStore(controller).group_states,
        setValue: () => {},
    });

    controller.__ivenDomPanel = { container, list, status };
    return controller.__ivenDomPanel;
}

function renderDomPanel(controller, descriptors) {
    const panel = ensureDomPanel(controller);
    if (!panel) return;
    const store = ensureStore(controller);
    panel.list.replaceChildren();

    if (!descriptors.length) {
        const empty = document.createElement("div");
        empty.textContent = "Nenhum grupo visual encontrado.";
        panel.list.append(empty);
    }

    for (const descriptor of descriptors) {
        const row = document.createElement("label");
        row.style.cssText = "display:flex;align-items:center;gap:7px;cursor:pointer";

        const checkbox = document.createElement("input");
        checkbox.type = "checkbox";
        checkbox.checked = descriptor.fixedTarget
            ? widgetValue(controller, descriptor.fixedTarget.key)
            : Boolean(store.group_states[descriptor.key] ?? true);
        checkbox.addEventListener("change", () => {
            if (descriptor.fixedTarget) {
                const widget = controller.widgets?.find(
                    (candidate) => candidate.name === descriptor.fixedTarget.key
                );
                if (widget) widget.value = checkbox.checked;
            } else {
                store.group_states[descriptor.key] = checkbox.checked;
            }
            applyController(controller);
        });

        const label = document.createElement("span");
        label.textContent = descriptor.label;
        row.append(checkbox, label);
        panel.list.append(row);
    }

    panel.status.textContent = store.last_status;
}

function refreshGroups(controller, { apply = true } = {}) {
    if (!controller?.graph || controller.comfyClass !== CONTROLLER_CLASS) return;

    const store = ensureStore(controller);
    const descriptors = groupDescriptors();
    const dynamicDescriptors = descriptors.filter((descriptor) => !descriptor.fixedTarget);
    const validKeys = new Set(dynamicDescriptors.map((descriptor) => descriptor.key));

    for (const widget of [...(controller.widgets ?? [])]) {
        if (widget.__ivenGroupKey && !validKeys.has(widget.__ivenGroupKey)) {
            removeDynamicWidget(controller, widget);
        }
    }

    for (const descriptor of dynamicDescriptors) {
        store.group_states[descriptor.key] ??= true;
    }

    for (const key of Object.keys(store.group_states)) {
        if (!validKeys.has(key)) delete store.group_states[key];
    }

    store.last_status = `${descriptors.length} grupo(s) carregado(s); ${dynamicDescriptors.length} controle(s) dinâmico(s).`;
    const statusWidget = controller.widgets?.find((widget) => widget.name === "status");
    if (statusWidget) statusWidget.value = store.last_status;
    renderDomPanel(controller, descriptors);

    // Do not use computeSize here: DOM widgets can report a transient height,
    // which used to shrink the node every time a button was pressed.
    ensureNodeSize(controller);
    setGraphDirty();
    if (apply) applyController(controller);
}

function applyController(controller, { recordUndo = true } = {}) {
    if (!controller?.graph || controller.comfyClass !== CONTROLLER_CLASS) return;

    const store = ensureStore(controller);
    const descriptors = groupDescriptors();
    const found = new Set();
    let changed = 0;

    if (recordUndo) app.graph?.beforeChange?.();

    for (const descriptor of descriptors) {
        const { group, fixedTarget: target, key } = descriptor;
        if (target) found.add(target.key);

        const enabled = target
            ? widgetValue(controller, target.key)
            : Boolean(store.group_states[key] ?? true);
        const groupKey = target
            ? `fixed:${target.key}:${normalizeName(groupTitle(group))}`
            : `dynamic:${key}`;
        store.original_modes[groupKey] ??= {};

        for (const node of nodesInside(group)) {
            if (!node || node === controller || node.comfyClass === CONTROLLER_CLASS) continue;
            const nodeKey = String(node.id);

            if (!enabled) {
                if (!(nodeKey in store.original_modes[groupKey])) {
                    store.original_modes[groupKey][nodeKey] = Number.isInteger(node.mode) ? node.mode : 0;
                }
                if (node.mode !== NEVER_MODE) {
                    node.mode = NEVER_MODE;
                    changed += 1;
                }
            } else if (nodeKey in store.original_modes[groupKey]) {
                const previousMode = store.original_modes[groupKey][nodeKey];
                if (node.mode !== previousMode) {
                    node.mode = previousMode;
                    changed += 1;
                }
                delete store.original_modes[groupKey][nodeKey];
            }
        }
    }

    if (recordUndo) app.graph?.afterChange?.();

    const missing = TARGETS.filter((target) => !found.has(target.key)).map((target) => target.label);
    store.last_status = missing.length
        ? `${changed} node(s) atualizado(s) em ${descriptors.length} grupo(s). Presets ausentes: ${missing.join(", ")}.`
        : `${changed} node(s) atualizado(s) em ${descriptors.length} grupo(s).`;

    const statusWidget = controller.widgets?.find((widget) => widget.name === "status");
    if (statusWidget) statusWidget.value = store.last_status;
    if (controller.__ivenDomPanel) controller.__ivenDomPanel.status.textContent = store.last_status;

    if (changed) setGraphDirty();
}

function installControllerUi(node) {
    if (node.__ivenControllerInstalled) {
        ensureDomPanel(node);
        refreshGroups(node, { apply: false });
        return;
    }
    node.__ivenControllerInstalled = true;
    if (!node.title || LEGACY_TITLES.has(String(node.title).trim())) {
        node.title = DISPLAY_NAME;
    }
    ensureStore(node);
    ensureDomPanel(node);

    for (const target of TARGETS) {
        const widget = node.widgets?.find((candidate) => candidate.name === target.key);
        if (!widget) continue;
        const originalCallback = widget.callback;
        widget.callback = function (value) {
            originalCallback?.call(this, value);
            applyController(node);
        };
    }

    const refreshButton = node.addWidget("button", "ATUALIZAR GRUPOS", null, () => {
        refreshGroups(node);
    });
    refreshButton.serialize = false;

    const applyButton = node.addWidget("button", "APLICAR AOS GRUPOS", null, () => {
        applyController(node);
    });
    applyButton.serialize = false;

    const status = node.addWidget(
        "text",
        "status",
        ensureStore(node).last_status,
        () => {},
        { multiline: true }
    );
    status.serialize = false;
    status.disabled = true;
    ensureNodeSize(node);
    queueMicrotask(() => refreshGroups(node, { apply: false }));
}

console.info(`[${DISPLAY_NAME}] Frontend extension loaded.`);

app.registerExtension({
    name: "webchicken.workflow-groupmanager.v1",

    async beforeRegisterNodeDef(nodeType, nodeData) {
        if (nodeData.name !== CONTROLLER_CLASS) return;
        const originalOnCreated = nodeType.prototype.onNodeCreated;
        nodeType.prototype.onNodeCreated = function () {
            originalOnCreated?.apply(this, arguments);
            installControllerUi(this);
        };
    },

    nodeCreated(node) {
        if (node.comfyClass !== CONTROLLER_CLASS) return;
        installControllerUi(node);
    },

    loadedGraphNode(node) {
        if (node.comfyClass !== CONTROLLER_CLASS) return;
        installControllerUi(node);
        queueMicrotask(() => {
            refreshGroups(node, { apply: false });
            applyController(node, { recordUndo: false });
        });
    },

    async afterConfigureGraph() {
        for (const node of app.graph?._nodes ?? []) {
            if (node.comfyClass === CONTROLLER_CLASS) {
                installControllerUi(node);
                refreshGroups(node, { apply: false });
                applyController(node, { recordUndo: false });
            }
        }
    },
});

export { CONTROLLER_CLASS, NEVER_MODE, TARGETS, groupDescriptors, normalizeName };
