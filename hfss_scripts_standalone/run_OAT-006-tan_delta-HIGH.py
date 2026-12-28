import ScriptEnv
ScriptEnv.Initialize("Ansoft.ElectronicsDesktop")
oDesktop.RestoreWindow()

# Use already-open project
oProject = oDesktop.GetActiveProject()
oDesktop.AddMessage("", "", 0, "PROJECT: " + oProject.GetName())

designs = oProject.GetTopDesignList()
oDesktop.AddMessage("", "", 0, "NUMBER OF DESIGNS: " + str(len(designs)))
oDesign = oProject.SetActiveDesign(designs[0])
oDesktop.AddMessage("", "", 0, "ACTIVE DESIGN: " + oDesign.GetName())

# Set design variables for OAT-006-tan_delta-HIGH
variables = [
    ("Wf", "2.4mm"),
    ("Wt", "3.0mm"),
    ("a", "1.9mm"),
    ("h_sub", "1.6mm"),
    ("eps_r", "6.0"),
    ("tan_delta", "0.012"),
    ("Ls", "56.25mm"),
    ("Ws", "34.0mm"),
    ("t_metal", "0.001mm"),
    ("s", "0.1mm"),
    ("p", "2.0mm"),
]

for name, value in variables:
    try:
        oDesign.ChangeProperty([
            "NAME:AllTabs",
            ["NAME:LocalVariableTab",
                ["NAME:PropServers", "LocalVariables"],
                ["NAME:ChangedProps",
                    ["NAME:" + name, "Value:=", value]]]
        ])
        oDesktop.AddMessage("", "", 0, "SET " + name + " = " + value)
    except Exception as e:
        oDesktop.AddMessage("", "", 0, "WARNING: Could not set " + name + ": " + str(e))

# Analyze the design
oDesktop.AddMessage("", "", 0, "Starting simulation for OAT-006-tan_delta-HIGH...")
try:
    oDesign.Analyze("Setup_S28")
    oDesktop.AddMessage("", "", 0, "Simulation complete for OAT-006-tan_delta-HIGH")
except Exception as e:
    oDesktop.AddMessage("", "", 0, "SIMULATION ERROR: " + str(e))

# Create Far Fields setup if not exists
try:
    rf_module = oDesign.GetModule("RadField")
    rf_module.InsertFarFieldSphereSetup(["NAME:3D",
        "UseCustomRadiationSurface:=", False,
        "ThetaStart:=", "0deg", "ThetaStop:=", "180deg", "ThetaStep:=", "5deg",
        "PhiStart:=", "0deg", "PhiStop:=", "360deg", "PhiStep:=", "5deg",
        "UseLocalCS:=", False])
    oDesktop.AddMessage("", "", 0, "Created Far Fields setup: 3D")
except Exception as e:
    oDesktop.AddMessage("", "", 0, "Far Fields setup: " + str(e))

# Export reports
rep = oDesign.GetModule("ReportSetup")
out_dir = r"C:/Users/Administrator/Desktop/Antenna_Surrogate_UQ_ReferenceHASSANSIDE/data/raw"

def safe_export(report_name, report_type, display_type, solution_name, sim_ctx, point_set, expressions, filepath):
    try:
        rep.CreateReport(report_name, report_type, display_type, solution_name, sim_ctx, point_set, expressions, [])
        rep.ExportToFile(report_name, filepath)
        oDesktop.AddMessage("", "", 0, "EXPORTED: " + filepath)
    except Exception as e:
        oDesktop.AddMessage("", "", 0, "EXPORT FAILED: " + filepath + " - " + str(e))

# Export S11 (Modal Solution Data)
safe_export(
    "S11_export", "Modal Solution Data", "Rectangular Plot",
    "Setup_S28 : Broad",
    ["Domain:=", "Sweep"],
    ["Freq:=", ["All"]],
    ["X Component:=", "Freq", "Y Component:=", ["dB(S(1,1))"]],
    out_dir + "/OAT-006-tan_delta-HIGH_S11.csv"
)

# Export Realized Gain (Far Fields)
safe_export(
    "Gain_export", "Far Fields", "Rectangular Plot",
    "Setup_S28 : Broad",
    ["Context:=", "3D"],
    ["Freq:=", ["All"], "Theta:=", ["0deg"], "Phi:=", ["0deg"]],
    ["X Component:=", "Freq", "Y Component:=", ["dB(RealizedGainTotal)"]],
    out_dir + "/OAT-006-tan_delta-HIGH_Gain.csv"
)

# Export Radiation Efficiency (Far Fields)
safe_export(
    "Eff_export", "Far Fields", "Rectangular Plot",
    "Setup_S28 : Broad",
    ["Context:=", "3D"],
    ["Freq:=", ["All"], "Theta:=", ["0deg"], "Phi:=", ["0deg"]],
    ["X Component:=", "Freq", "Y Component:=", ["RadiationEfficiency"]],
    out_dir + "/OAT-006-tan_delta-HIGH_Eff.csv"
)

# Try to save project as NEW name (original ourproject.aedt is NOT overwritten)
try:
    save_path = r"C:/Users/Administrator/Desktop/Antenna_Surrogate_UQ_ReferenceHASSANSIDE/hfss_projects/OAT-006-tan_delta-HIGH.aedt"
    oProject.SaveAs(save_path, True)
    oDesktop.AddMessage("", "", 0, "Project saved as: " + save_path)
except Exception as e:
    oDesktop.AddMessage("", "", 0, "SAVE WARNING: " + str(e))

oDesktop.AddMessage("", "", 0, "All done for OAT-006-tan_delta-HIGH!")
