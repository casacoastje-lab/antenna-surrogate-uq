"""
generate_all_oat_scripts.py — Generate 19 HFSS scripts from the template.
"""

import os

BASE = r"C:\Users\Administrator\Desktop\Antenna_Surrogate_UQ_ReferenceHASSANSIDE"
SCRIPT_DIR = os.path.join(BASE, "hfss_scripts_final")

# All 19 OAT designs: (design_id, param_name, level, param_values_dict)
PARAMS_BASE = {
    "Wf": "2.4mm", "Wt": "3.0mm", "a": "1.9mm", "h_sub": "1.6mm",
    "eps_r": "6.0", "tan_delta": "0.01", "Ls": "56.25mm", "Ws": "34.0mm",
    "t_metal": "0.001mm", "s": "0.1mm", "p": "2.0mm"
}

# OAT variations: (design_id, param_to_change, new_value)
OAT_VARIATIONS = [
    ("BASE-000-NOMINAL", None, None),
    ("OAT-001-Wf-LOW", "Wf", "2.35mm"),
    ("OAT-001-Wf-HIGH", "Wf", "2.45mm"),
    ("OAT-002-Wt-LOW", "Wt", "2.95mm"),
    ("OAT-002-Wt-HIGH", "Wt", "3.05mm"),
    ("OAT-003-a-LOW", "a", "1.85mm"),
    ("OAT-003-a-HIGH", "a", "1.95mm"),
    ("OAT-004-h_sub-LOW", "h_sub", "1.5mm"),
    ("OAT-004-h_sub-HIGH", "h_sub", "1.7mm"),
    ("OAT-005-eps_r-LOW", "eps_r", "5.8"),
    ("OAT-005-eps_r-HIGH", "eps_r", "6.2"),
    ("OAT-006-tan_delta-LOW", "tan_delta", "0.008"),
    ("OAT-006-tan_delta-HIGH", "tan_delta", "0.012"),
    ("OAT-007-Ls-LOW", "Ls", "55.75mm"),
    ("OAT-007-Ls-HIGH", "Ls", "56.75mm"),
    ("OAT-008-Ws-LOW", "Ws", "33.5mm"),
    ("OAT-008-Ws-HIGH", "Ws", "34.5mm"),
    ("OAT-009-t_metal-LOW", "t_metal", "0.0008mm"),
    ("OAT-009-t_metal-HIGH", "t_metal", "0.0012mm"),
]

TEMPLATE = '''import ScriptEnv
ScriptEnv.Initialize("Ansoft.ElectronicsDesktop")
oDesktop.RestoreWindow()

oProject = oDesktop.GetActiveProject()
designs_list = oProject.GetTopDesignList()
oDesign = oProject.SetActiveDesign(designs_list[0])

DESIGN_ID = "{design_id}"
PARAMS = {{
{param_lines}
}}

oDesktop.AddMessage("", "", 0, "=== START: " + DESIGN_ID + " ===")

# Set parameters
for name, value in PARAMS.items():
    try:
        oDesign.ChangeProperty([
            "NAME:AllTabs",
            ["NAME:LocalVariableTab",
                ["NAME:PropServers", "LocalVariables"],
                ["NAME:ChangedProps",
                    ["NAME:" + name, "Value:=", value]]]
        ])
        oDesktop.AddMessage("", "", 0, "  SET " + name + " = " + value)
    except Exception as e:
        oDesktop.AddMessage("", "", 0, "  WARNING: " + name + " -> " + str(e))

# Run simulation
oDesktop.AddMessage("", "", 0, "--- Running simulation ---")
try:
    oDesign.Analyze("Setup_S28")
    oDesktop.AddMessage("", "", 0, "  Simulation complete!")
except Exception as e:
    oDesktop.AddMessage("", "", 0, "  SIMULATION ERROR: " + str(e))

# Export CSVs
oDesktop.AddMessage("", "", 0, "--- Exporting CSVs ---")
oReport = oDesign.GetModule("ReportSetup")
out_dir = r"C:/Users/Administrator/Desktop/Antenna_Surrogate_UQ_ReferenceHASSANSIDE/data/raw"

def safe_export(report_name, filepath):
    try:
        oReport.ExportToFile(report_name, filepath)
        oDesktop.AddMessage("", "", 0, "  EXPORTED: " + filepath.split("/")[-1])
    except Exception as e:
        oDesktop.AddMessage("", "", 0, "  SKIP: " + report_name)

safe_export("S11", out_dir + "/{design_id}_S11.csv")
safe_export("final_PeakGain_2p4", out_dir + "/{design_id}_Gain24.csv")
safe_export("final_PeakGain_5p8", out_dir + "/{design_id}_Gain58.csv")
safe_export("final_RadEff_2p4", out_dir + "/{design_id}_Eff24.csv")
safe_export("final_RadEff_5p8", out_dir + "/{design_id}_Eff58.csv")

# Save project
save_path = r"C:/Users/Administrator/Desktop/Antenna_Surrogate_UQ_ReferenceHASSANSIDE/hfss_projects/{design_id}.aedt"
try:
    oProject.SaveAs(save_path)
    oDesktop.AddMessage("", "", 0, "  Saved: {design_id}.aedt")
except Exception as e:
    oDesktop.AddMessage("", "", 0, "  Save error: " + str(e))

oDesktop.AddMessage("", "", 0, "=== DONE: " + DESIGN_ID + " ===")
'''

for design_id, param_name, new_value in OAT_VARIATIONS:
    params = dict(PARAMS_BASE)
    if param_name:
        params[param_name] = new_value
    
    param_lines = ",\n".join(
        '    "{k}": "{v}"'.format(k=k, v=v) 
        for k, v in params.items()
    )
    
    content = TEMPLATE.format(
        design_id=design_id,
        param_lines=param_lines
    )
    
    script_path = os.path.join(SCRIPT_DIR, "run_" + design_id + ".py")
    with open(script_path, "w") as f:
        f.write(content)
    
    print("Created: run_" + design_id + ".py")

print("\nTotal: " + str(len(OAT_VARIATIONS)) + " scripts")
print("Location: " + SCRIPT_DIR)
