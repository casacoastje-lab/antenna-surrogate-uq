import ScriptEnv
ScriptEnv.Initialize("Ansoft.ElectronicsDesktop")
oDesktop.RestoreWindow()

oProject = oDesktop.GetActiveProject()
designs_list = oProject.GetTopDesignList()
oDesign = oProject.SetActiveDesign(designs_list[0])

DESIGN_ID = "OAT-006-tan_delta-HIGH"
PARAMS = {
    "Wf": "2.4mm",
    "Wt": "3.0mm",
    "a": "1.9mm",
    "h_sub": "1.6mm",
    "eps_r": "6.0",
    "tan_delta": "0.012",
    "Ls": "56.25mm",
    "Ws": "34.0mm",
    "t_metal": "0.001mm",
    "s": "0.1mm",
    "p": "2.0mm"
}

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

safe_export("S11", out_dir + "/OAT-006-tan_delta-HIGH_S11.csv")
safe_export("final_PeakGain_2p4", out_dir + "/OAT-006-tan_delta-HIGH_Gain24.csv")
safe_export("final_PeakGain_5p8", out_dir + "/OAT-006-tan_delta-HIGH_Gain58.csv")
safe_export("final_RadEff_2p4", out_dir + "/OAT-006-tan_delta-HIGH_Eff24.csv")
safe_export("final_RadEff_5p8", out_dir + "/OAT-006-tan_delta-HIGH_Eff58.csv")

# Save project
save_path = r"C:/Users/Administrator/Desktop/Antenna_Surrogate_UQ_ReferenceHASSANSIDE/hfss_projects/OAT-006-tan_delta-HIGH.aedt"
try:
    oProject.SaveAs(save_path)
    oDesktop.AddMessage("", "", 0, "  Saved: OAT-006-tan_delta-HIGH.aedt")
except Exception as e:
    oDesktop.AddMessage("", "", 0, "  Save error: " + str(e))

oDesktop.AddMessage("", "", 0, "=== DONE: " + DESIGN_ID + " ===")
