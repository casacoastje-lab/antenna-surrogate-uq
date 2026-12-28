"""
run_oat_design.py — Complete OAT run script for HFSS.

For each design:
1. Sets the 9 input parameters
2. Runs Setup_S28 analysis
3. Exports S11, Gain, Efficiency CSVs
4. Saves project as new .aedt file

Usage: Run via HFSS Tools > Run Script
"""

import ScriptEnv
ScriptEnv.Initialize("Ansoft.ElectronicsDesktop")
oDesktop.RestoreWindow()

oProject = oDesktop.GetActiveProject()
designs_list = oProject.GetTopDesignList()
oDesign = oProject.SetActiveDesign(designs_list[0])

# ============================================================
# EDIT THIS SECTION FOR EACH OAT DESIGN
# ============================================================
DESIGN_ID = "BASE-000-NOMINAL"  # <-- CHANGE THIS

# Parameter values (from oat_requests.csv)
PARAMS = {
    "Wf": "2.4mm",
    "Wt": "3.0mm",
    "a": "1.9mm",
    "h_sub": "1.6mm",
    "eps_r": "6.0",
    "tan_delta": "0.01",
    "Ls": "56.25mm",
    "Ws": "34.0mm",
    "t_metal": "0.001mm",
    "s": "0.1mm",
    "p": "2.0mm",
}
# ============================================================

oDesktop.AddMessage("", "", 0, "=== START: " + DESIGN_ID + " ===")

# Step 1: Set parameters
oDesktop.AddMessage("", "", 0, "--- Setting parameters ---")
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

# Step 2: Run simulation
oDesktop.AddMessage("", "", 0, "--- Running simulation ---")
try:
    oDesign.Analyze("Setup_S28")
    oDesktop.AddMessage("", "", 0, "  Simulation complete!")
except Exception as e:
    oDesktop.AddMessage("", "", 0, "  SIMULATION ERROR: " + str(e))

# Step 3: Export CSVs
oDesktop.AddMessage("", "", 0, "--- Exporting CSVs ---")
oReport = oDesign.GetModule("ReportSetup")

import os
out_dir = r"C:/Users/Administrator/Desktop/Antenna_Surrogate_UQ_ReferenceHASSANSIDE/data/raw"

def safe_export(report_name, filepath):
    """Export a report to CSV, creating it first if needed."""
    try:
        oReport.ExportToFile(report_name, filepath)
        oDesktop.AddMessage("", "", 0, "  EXPORTED: " + os.path.basename(filepath))
        return True
    except Exception as e:
        oDesktop.AddMessage("", "", 0, "  SKIP: " + report_name + " -> " + str(e)[:60])
        return False

# Export S11 (501-point sweep)
safe_export("S11", out_dir + "/" + DESIGN_ID + "_S11.csv")

# Export Gain at 2.4 GHz
safe_export("final_PeakGain_2p4", out_dir + "/" + DESIGN_ID + "_Gain24.csv")

# Export Gain at 5.8 GHz
safe_export("final_PeakGain_5p8", out_dir + "/" + DESIGN_ID + "_Gain58.csv")

# Export Efficiency at 2.4 GHz
safe_export("final_RadEff_2p4", out_dir + "/" + DESIGN_ID + "_Eff24.csv")

# Export Efficiency at 5.8 GHz
safe_export("final_RadEff_5p8", out_dir + "/" + DESIGN_ID + "_Eff58.csv")

# Step 4: Save project
oDesktop.AddMessage("", "", 0, "--- Saving project ---")
save_path = r"C:/Users/Administrator/Desktop/Antenna_Surrogate_UQ_ReferenceHASSANSIDE/hfss_projects/" + DESIGN_ID + ".aedt"
try:
    oProject.SaveAs(save_path)
    oDesktop.AddMessage("", "", 0, "  Saved: " + save_path)
except Exception as e:
    oDesktop.AddMessage("", "", 0, "  Save error: " + str(e))

oDesktop.AddMessage("", "", 0, "=== DONE: " + DESIGN_ID + " ===")
