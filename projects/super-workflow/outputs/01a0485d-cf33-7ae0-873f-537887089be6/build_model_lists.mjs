import fs from "node:fs/promises";
import path from "node:path";
import { SpreadsheetFile, Workbook } from "@oai/artifact-tool";

const outputDir = path.resolve(".");
const sourcePath = path.resolve("../../model_cleanup_candidates_2026-08-28.csv");
const outputPath = path.join(outputDir, "modelos_nao_usados_por_instalacao_2026-08-28.xlsx");

const csv = await fs.readFile(sourcePath, "utf8");
const lines = csv.trim().split(/\r?\n/).slice(1);
const rows = lines.map((line) => {
  const first = line.indexOf(",");
  const second = line.indexOf(",", first + 1);
  const size = Number(line.slice(0, first));
  const fullPath = line.slice(second + 1);
  return { size, fullPath };
});

const installations = [
  {
    key: "shared",
    sheet: "ComfyUI Shared",
    label: "ComfyUI-Shared",
    root: "C:\\Users\\samoo\\ComfyUI-Shared\\models",
  },
  {
    key: "main",
    sheet: "ComfyUI main",
    label: "ComfyUI_main",
    root: "C:\\Users\\samoo\\Documentos\\ComfyUI_main\\models",
  },
  {
    key: "install",
    sheet: "ComfyUI Install",
    label: "ComfyUI-Install",
    root: "C:\\Users\\samoo\\ComfyUI-Installs\\ComfyUI\\ComfyUI\\models",
  },
];

for (const install of installations) {
  install.rows = rows
    .filter((row) => row.fullPath.toLowerCase().startsWith(install.root.toLowerCase()))
    .map((row) => {
      const relative = row.fullPath.slice(install.root.length).replace(/^\\+/, "");
      const parts = relative.split("\\");
      return {
        size: row.size,
        name: parts.at(-1),
        category: parts.length > 1 ? parts[0] : "raiz",
        fullPath: row.fullPath,
        status: "Revisar",
      };
    })
    .sort((a, b) => b.size - a.size);
}

const workbook = Workbook.create();
const summary = workbook.worksheets.add("Resumo");
for (const install of installations) workbook.worksheets.add(install.sheet);

const colors = {
  navy: "#16324F",
  blue: "#245B8A",
  paleBlue: "#EAF2F8",
  paleGold: "#FFF4CC",
  paleGreen: "#E8F5E9",
  paleRed: "#FDECEC",
  text: "#243447",
  line: "#D7E0E8",
  white: "#FFFFFF",
};

for (const install of installations) {
  const sheet = workbook.worksheets.getItem(install.sheet);
  const endRow = 4 + install.rows.length;
  sheet.showGridLines = false;
  sheet.freezePanes.freezeRows(4);
  sheet.mergeCells("A1:E1");
  sheet.getRange("A1").values = [[`Candidatos sem referência recente — ${install.label}`]];
  sheet.getRange("A1:E1").format = {
    fill: colors.navy,
    font: { bold: true, color: colors.white, size: 15 },
    verticalAlignment: "center",
  };
  sheet.getRange("A1:E1").format.rowHeight = 30;
  sheet.mergeCells("A2:E2");
  sheet.getRange("A2").values = [[`Diretório: ${install.root}`]];
  sheet.getRange("A2:E2").format = {
    fill: colors.paleBlue,
    font: { color: colors.text, italic: true },
    verticalAlignment: "center",
  };
  sheet.getRange("A4:E4").values = [["Tamanho (GiB)", "Arquivo", "Subpasta", "Caminho completo", "Decisão"]];
  sheet.getRange("A4:E4").format = {
    fill: colors.blue,
    font: { bold: true, color: colors.white },
    borders: { preset: "outside", style: "thin", color: colors.navy },
  };
  const values = install.rows.map((row) => [row.size, row.name, row.category, row.fullPath, row.status]);
  sheet.getRange(`A5:E${endRow}`).values = values;
  sheet.getRange(`A5:A${endRow}`).format.numberFormat = "0.000";
  sheet.getRange(`A5:A${endRow}`).format.horizontalAlignment = "right";
  sheet.getRange(`A5:E${endRow}`).format.font = { color: colors.text, size: 10 };
  sheet.getRange(`A5:E${endRow}`).format.borders = {
    insideHorizontal: { style: "thin", color: colors.line },
  };
  sheet.getRange(`E5:E${endRow}`).dataValidation = {
    rule: { type: "list", values: ["Revisar", "Manter", "Excluir"] },
  };
  sheet.getRange(`E5:E${endRow}`).conditionalFormats.add("containsText", {
    text: "Excluir",
    format: { fill: colors.paleRed, font: { color: "#9B1C1C", bold: true } },
  });
  sheet.getRange(`E5:E${endRow}`).conditionalFormats.add("containsText", {
    text: "Manter",
    format: { fill: colors.paleGreen, font: { color: "#256029", bold: true } },
  });
  sheet.getRange(`E5:E${endRow}`).conditionalFormats.add("containsText", {
    text: "Revisar",
    format: { fill: colors.paleGold, font: { color: "#7A5D00" } },
  });
  sheet.tables.add(`A4:E${endRow}`, true, `${install.key}CandidatesTable`).style = "TableStyleMedium2";
  sheet.getRange("A:A").format.columnWidth = 14;
  sheet.getRange("B:B").format.columnWidth = 48;
  sheet.getRange("C:C").format.columnWidth = 22;
  sheet.getRange("D:D").format.columnWidth = 100;
  sheet.getRange("E:E").format.columnWidth = 14;
  sheet.getRange(`B5:D${endRow}`).format.wrapText = false;
}

summary.showGridLines = false;
summary.mergeCells("A1:D1");
summary.getRange("A1").values = [["Modelos não referenciados — separados por instalação"]];
summary.getRange("A1:D1").format = {
  fill: colors.navy,
  font: { bold: true, color: colors.white, size: 16 },
  verticalAlignment: "center",
};
summary.getRange("A1:D1").format.rowHeight = 32;
summary.mergeCells("A2:D2");
summary.getRange("A2").values = [["Janela auditada: 2026-07-29 a 2026-08-28. Nenhum modelo foi removido."]];
summary.getRange("A2:D2").format = { fill: colors.paleBlue, font: { color: colors.text, italic: true } };
summary.getRange("A4:D4").values = [["Instalação", "Diretório", "Candidatos", "Espaço (GiB)"]];
summary.getRange("A4:D4").format = { fill: colors.blue, font: { bold: true, color: colors.white } };
summary.getRange("A5:B7").values = installations.map((install) => [install.label, install.root]);
summary.getRange("C5").formulas = [["=COUNTA('ComfyUI Shared'!A5:A61)"]];
summary.getRange("C6").formulas = [["=COUNTA('ComfyUI main'!A5:A90)"]];
summary.getRange("C7").formulas = [["=COUNTA('ComfyUI Install'!A5:A5)"]];
summary.getRange("D5").formulas = [["=SUM('ComfyUI Shared'!A5:A61)"]];
summary.getRange("D6").formulas = [["=SUM('ComfyUI main'!A5:A90)"]];
summary.getRange("D7").formulas = [["=SUM('ComfyUI Install'!A5:A5)"]];
summary.getRange("A8:B8").merge();
summary.getRange("A8").values = [["Total"]];
summary.getRange("C8").formulas = [["=SUM(C5:C7)"]];
summary.getRange("D8").formulas = [["=SUM(D5:D7)"]];
summary.getRange("A8:D8").format = { fill: colors.paleGold, font: { bold: true, color: colors.text }, borders: { preset: "doubleBottom", style: "medium", color: colors.navy } };
summary.getRange("C5:C8").format.numberFormat = "#,##0";
summary.getRange("D5:D8").format.numberFormat = "0.000";
summary.getRange("A4:D8").format.borders = { insideHorizontal: { style: "thin", color: colors.line } };
summary.mergeCells("A10:D11");
summary.getRange("A10").values = [["Use a coluna Decisão em cada aba para marcar Revisar, Manter ou Excluir. A ausência de referência recente não prova que o modelo é dispensável para workflows antigos ou carregamento dinâmico."]];
summary.getRange("A10:D11").format = { fill: "#F7F9FB", font: { color: colors.text }, wrapText: true, borders: { preset: "outside", style: "thin", color: colors.line } };
summary.getRange("A:A").format.columnWidth = 22;
summary.getRange("B:B").format.columnWidth = 85;
summary.getRange("C:C").format.columnWidth = 14;
summary.getRange("D:D").format.columnWidth = 16;
summary.freezePanes.freezeRows(4);

const checks = [];
checks.push((await workbook.inspect({ kind: "table", range: "Resumo!A1:D11", include: "values,formulas", tableMaxRows: 15, tableMaxCols: 6 })).ndjson);
checks.push((await workbook.inspect({ kind: "match", searchTerm: "#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A", options: { useRegex: true, maxResults: 100 }, summary: "final formula error scan" })).ndjson);

for (const sheetName of ["Resumo", ...installations.map((item) => item.sheet)]) {
  const range = sheetName === "Resumo" ? "A1:D11" : "A1:E25";
  const preview = await workbook.render({ sheetName, range, scale: 1.25, format: "png" });
  const safe = sheetName.toLowerCase().replaceAll(" ", "_");
  await fs.writeFile(path.join(outputDir, `preview_${safe}.png`), new Uint8Array(await preview.arrayBuffer()));
}

const out = await SpreadsheetFile.exportXlsx(workbook);
await out.save(outputPath);
console.log(JSON.stringify({ outputPath, rows: rows.length, checks }));
