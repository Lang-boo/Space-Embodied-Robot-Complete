using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using System.Text;
using System.Xml;
using SolidWorks.Interop.sldworks;

public static class SerEngineeringVisualV1Builder
{
    private const string Status = "ENGINEERING_VISUAL";
    private const string Profile = "COMPETITION_DISPLAY_V0";
    private const string ClaimLimit =
        "ENGINEERING_VISUAL_MECHANICAL_PROTOTYPE_WITH_PHYSICAL_LIMITATIONS";
    private const double BodyX = 0.3405;
    private const double BodyY = 0.2263;
    private const double BodyZ = 0.2263;
    private const double TaskFaceX = 0.17025;
    private const double MountX = 0.18525;
    private const double PanelSpan = 0.200;
    private const double PanelChord = 0.227;
    private const double PanelThickness = 0.006;

    private static ISldWorks sw;
    private static string projectRoot;
    private static string cadRoot;
    private static string evidenceDir;
    private static string partTemplate;
    private static string assemblyTemplate;
    private static readonly List<string> generatedFiles = new List<string>();
    private static readonly List<string> diagnostics = new List<string>();
    private static readonly List<ViewRecord> views = new List<ViewRecord>();

    private static readonly double[] DarkBlue =
        { 0.05, 0.18, 0.45, 0.20, 0.75, 0.25, 0.35, 0.00, 0.00 };
    private static readonly double[] Cyan =
        { 0.10, 0.72, 0.82, 0.20, 0.72, 0.25, 0.35, 0.08, 0.00 };
    private static readonly double[] LightBlue =
        { 0.30, 0.65, 0.95, 0.20, 0.72, 0.25, 0.35, 0.12, 0.00 };
    private static readonly double[] Orange =
        { 0.95, 0.42, 0.05, 0.20, 0.72, 0.25, 0.35, 0.18, 0.00 };
    private static readonly double[] Gray =
        { 0.42, 0.45, 0.50, 0.20, 0.72, 0.25, 0.30, 0.12, 0.00 };
    private static readonly double[] Black =
        { 0.05, 0.06, 0.08, 0.20, 0.72, 0.25, 0.30, 0.02, 0.00 };

    private const string GeneralWatermark =
        "ENGINEERING VISUAL MECHANICAL PROTOTYPE\n" +
        "NON-FLIGHT COMPETITION DISPLAY\n" +
        "NO DYNAMICS USE / NOT VENDOR EXACT CAD\n" +
        "PROFILE: COMPETITION_DISPLAY_V0";

    public static string Run(string root, string solidWorksRoot)
    {
        CultureInfo.CurrentCulture = CultureInfo.InvariantCulture;
        CultureInfo.CurrentUICulture = CultureInfo.InvariantCulture;
        generatedFiles.Clear();
        views.Clear();
        diagnostics.Clear();
        projectRoot = root;
        cadRoot = Path.Combine(
            root, "20_engineering", "cad", "Space_Embodied_Robot_CAD_V1_0");
        evidenceDir = Path.Combine(cadRoot, "evidence");

        bool resumeAfterToolTimeout = Directory.Exists(cadRoot);
        if (resumeAfterToolTimeout)
        {
            RequireFile(Path.Combine(
                evidenceDir, "resume_after_tool_timeout.marker"));
        }

        partTemplate = Path.Combine(solidWorksRoot, "DocumentTemplates", "零件.PRTDOT");
        assemblyTemplate = Path.Combine(
            solidWorksRoot, "DocumentTemplates", "装配体.asmdot");
        RequireFile(partTemplate);
        RequireFile(assemblyTemplate);
        Directory.CreateDirectory(evidenceDir);

        sw = (ISldWorks)Activator.CreateInstance(
            Type.GetTypeFromProgID("SldWorks.Application"));
        sw.Visible = true;
        sw.CommandInProgress = true;

        bool oldInputDim = sw.GetUserPreferenceToggle(10);
        sw.SetUserPreferenceToggle(10, false);
        DateTime started = DateTime.Now;

        try
        {
            string skeletonPath = Path.Combine(
                cadRoot, "00_Master_Skeleton", "SER_Master_Skeleton_V1_0.SLDPRT");
            string framePath = Path.Combine(
                cadRoot, "01_Primary_Structure", "parts",
                "12U_Frame_Structure_Visual.SLDPRT");
            string decksPath = Path.Combine(
                cadRoot, "01_Primary_Structure", "parts",
                "12U_Equipment_Decks_Visual.SLDPRT");
            string panelsPath = Path.Combine(
                cadRoot, "01_Primary_Structure", "parts",
                "12U_External_Panels_Visual.SLDPRT");
            string taskFacePath = Path.Combine(
                cadRoot, "01_Primary_Structure", "parts",
                "Task_Face_Panel_Visual.SLDPRT");
            string railReferencePath = Path.Combine(
                cadRoot, "01_Primary_Structure", "parts",
                "Rail_Contact_Reference_Wire.SLDPRT");
            string primaryAssemblyPath = Path.Combine(
                cadRoot, "01_Primary_Structure",
                "12U_Structured_Bus_Visual.SLDASM");
            string adapterPath = Path.Combine(
                cadRoot, "02_Robot_Mount",
                "B601_Mount_Adapter_Visual.SLDPRT");
            string mountAssemblyPath = Path.Combine(
                cadRoot, "02_Robot_Mount",
                "B601_Mount_Module_Visual.SLDASM");
            string b601AssemblyPath = Path.Combine(
                cadRoot, "03_B601_Visual",
                "B601_Visual_Assembly.SLDASM");
            string panelLeftPath = Path.Combine(
                cadRoot, "04_Solar_Wings", "Solar_Wing_Left_Visual.SLDPRT");
            string panelRightPath = Path.Combine(
                cadRoot, "04_Solar_Wings", "Solar_Wing_Right_Visual.SLDPRT");
            string sensorPath = Path.Combine(
                cadRoot, "05_Sensor_Reference",
                "Sensor_Semantic_Reference.SLDPRT");
            string endReferencePath = Path.Combine(
                cadRoot, "06_End_Effector_Reference",
                "E_Virtual_Reference.SLDPRT");
            string rearServicePath = Path.Combine(
                cadRoot, "07_Rear_Service_Visual",
                "Rear_Service_Module_Visual.SLDPRT");
            string targetPath = Path.Combine(
                cadRoot, "08_Target_Scene_Reference",
                "Target_Scene_Reference_Visual.SLDPRT");
            string topAssemblyPath = Path.Combine(
                cadRoot, "Assembly", "Space_Embodied_Robot_V1_0.SLDASM");

            string urdfPath = Path.Combine(
                projectRoot, "20_engineering", "cad", "spacecraft_layout",
                "arm_b601_v1", "arm_b601_v1.urdf");
            string meshDir = Path.Combine(
                projectRoot, "20_engineering", "cad", "spacecraft_layout",
                "arm_b601_v1", "meshes_b601_gripper");
            RequireFile(urdfPath);
            if (!resumeAfterToolTimeout)
            {
                CreateMasterSkeleton(skeletonPath);
                CreateFrameStructure(framePath);
                CreateEquipmentDecks(decksPath);
                CreateExternalPanels(panelsPath);
                CreateTaskFace(taskFacePath);
                CreateRailReference(railReferencePath);
                CreatePrimaryStructureAssembly(
                    framePath, decksPath, panelsPath, taskFacePath,
                    railReferencePath, primaryAssemblyPath);
                CreateAdapterFromA3(adapterPath);
                CreateMountAssembly(adapterPath, mountAssemblyPath);

                UrdfData urdf = ParseUrdf(urdfPath);
                CreateEndEffectorReference(endReferencePath);
                CreateB601VisualAssembly(
                    urdf, urdfPath, meshDir,
                    Path.Combine(cadRoot, "03_B601_Visual", "links"),
                    endReferencePath, b601AssemblyPath);

                CreateSolarWing(panelLeftPath, true);
                CreateSolarWing(panelRightPath, false);
                CreateSensorReference(sensorPath);
                CreateRearService(rearServicePath);
            }
            else
            {
                RegisterResumeAssets();
            }

            CreateTopAssembly(
                skeletonPath, primaryAssemblyPath, mountAssemblyPath,
                b601AssemblyPath, panelLeftPath, panelRightPath,
                sensorPath, rearServicePath, topAssemblyPath);

            CreateExplodedReviewAssembly(
                primaryAssemblyPath, mountAssemblyPath, b601AssemblyPath,
                panelLeftPath, panelRightPath, sensorPath, rearServicePath,
                Path.Combine(cadRoot, "10_Review_Overlays",
                    "Review_Exploded_V1_0.SLDASM"));
            CreateSectionReviewAssembly(
                framePath, decksPath, taskFacePath, railReferencePath,
                mountAssemblyPath, b601AssemblyPath,
                panelLeftPath, panelRightPath, sensorPath, rearServicePath,
                Path.Combine(cadRoot, "10_Review_Overlays",
                    "Review_Three_Bay_Section_V1_0.SLDASM"));
            CreateSafeDisplayReviewAssembly(
                primaryAssemblyPath, mountAssemblyPath, b601AssemblyPath,
                panelLeftPath, panelRightPath, sensorPath, rearServicePath,
                Path.Combine(cadRoot, "10_Review_Overlays",
                    "Review_Safe_Display_V1_0.SLDASM"));
            CreateTargetReference(targetPath);
            CreateTargetScene(
                topAssemblyPath, targetPath,
                Path.Combine(cadRoot, "08_Target_Scene_Reference",
                    "Target_Scene_Reference.SLDASM"));

            WriteViewManifest();
            WriteComponentManifest();

            TimeSpan elapsed = DateTime.Now - started;
            StringBuilder output = new StringBuilder();
            output.AppendLine("RESULT|A4_B1_ENGINEERING_VISUAL_NATIVE_CAD_CREATED");
            output.AppendLine("SOLIDWORKS_VERSION|" + sw.RevisionNumber());
            output.AppendLine("PROFILE|" + Profile);
            output.AppendLine("STATUS|" + Status);
            output.AppendLine("VENDOR_STEP_USED|FALSE");
            output.AppendLine("NO_DYNAMICS_USE|TRUE");
            output.AppendLine("TARGET_IN_ACTIVE_ASSEMBLY|FALSE");
            output.AppendLine("CAD_FILES|" +
                generatedFiles.Count(x =>
                    x.EndsWith(".SLDPRT", StringComparison.OrdinalIgnoreCase) ||
                    x.EndsWith(".SLDASM", StringComparison.OrdinalIgnoreCase)));
            output.AppendLine("REVIEW_VIEWS|" + views.Count);
            output.AppendLine("ELAPSED_SEC|" +
                elapsed.TotalSeconds.ToString("F3", CultureInfo.InvariantCulture));
            foreach (string line in diagnostics)
            {
                output.AppendLine("CHECK|" + line);
            }
            string log = output.ToString();
            string logPath = Path.Combine(evidenceDir, "native_build.log");
            File.WriteAllText(logPath, log, new UTF8Encoding(false));
            generatedFiles.Add(logPath);

            int openErrors = 0;
            int openWarnings = 0;
            IModelDoc2 finalDoc = sw.OpenDoc6(
                topAssemblyPath, 2, 0, "", ref openErrors, ref openWarnings);
            if (finalDoc != null)
            {
                finalDoc.ShowNamedView2("", 7);
                finalDoc.ViewDisplayShaded();
                finalDoc.ViewZoomtofit2();
                finalDoc.GraphicsRedraw2();
            }
            return log;
        }
        catch (Exception ex)
        {
            string failure = Path.Combine(evidenceDir, "builder_failure.log");
            File.WriteAllText(
                failure,
                "A4_B1_BUILD_FAILED\n" + ex.ToString() + "\n",
                new UTF8Encoding(false));
            throw;
        }
        finally
        {
            sw.SetUserPreferenceToggle(10, oldInputDim);
            sw.CommandInProgress = false;
        }
    }

    private static void RegisterResumeAssets()
    {
        var nativePaths = new List<string>
        {
            Path.Combine(
                cadRoot, "00_Master_Skeleton",
                "SER_Master_Skeleton_V1_0.SLDPRT"),
            Path.Combine(
                cadRoot, "01_Primary_Structure", "parts",
                "12U_Frame_Structure_Visual.SLDPRT"),
            Path.Combine(
                cadRoot, "01_Primary_Structure", "parts",
                "12U_Equipment_Decks_Visual.SLDPRT"),
            Path.Combine(
                cadRoot, "01_Primary_Structure", "parts",
                "12U_External_Panels_Visual.SLDPRT"),
            Path.Combine(
                cadRoot, "01_Primary_Structure", "parts",
                "Task_Face_Panel_Visual.SLDPRT"),
            Path.Combine(
                cadRoot, "01_Primary_Structure", "parts",
                "Rail_Contact_Reference_Wire.SLDPRT"),
            Path.Combine(
                cadRoot, "01_Primary_Structure",
                "12U_Structured_Bus_Visual.SLDASM"),
            Path.Combine(
                cadRoot, "02_Robot_Mount",
                "B601_Mount_Adapter_Visual.SLDPRT"),
            Path.Combine(
                cadRoot, "02_Robot_Mount",
                "B601_Mount_Module_Visual.SLDASM"),
            Path.Combine(
                cadRoot, "03_B601_Visual",
                "B601_Joint_Frame_Overlay.SLDPRT"),
            Path.Combine(
                cadRoot, "03_B601_Visual",
                "B601_Visual_Assembly.SLDASM"),
            Path.Combine(
                cadRoot, "04_Solar_Wings",
                "Solar_Wing_Left_Visual.SLDPRT"),
            Path.Combine(
                cadRoot, "04_Solar_Wings",
                "Solar_Wing_Right_Visual.SLDPRT"),
            Path.Combine(
                cadRoot, "05_Sensor_Reference",
                "Sensor_Semantic_Reference.SLDPRT"),
            Path.Combine(
                cadRoot, "06_End_Effector_Reference",
                "E_Virtual_Reference.SLDPRT"),
            Path.Combine(
                cadRoot, "07_Rear_Service_Visual",
                "Rear_Service_Module_Visual.SLDPRT")
        };
        foreach (string link in new[]
        {
            "base_link", "link1", "link2", "link3", "link4",
            "link5", "link6", "gripper_link", "gripper_left",
            "gripper_right"
        })
        {
            nativePaths.Add(Path.Combine(
                cadRoot, "03_B601_Visual", "links",
                link + "_visual.SLDPRT"));
        }
        foreach (string path in nativePaths)
        {
            RequireFile(path);
            generatedFiles.Add(path);
        }

        string b601View = Path.Combine(
            evidenceDir, "06_B601_link_joint_frame_q0.bmp");
        RequireFile(b601View);
        generatedFiles.Add(b601View);
        views.Add(new ViewRecord(
            "A4-VIEW-06",
            "06_B601_link_joint_frame_q0.bmp",
            "B601 10-link/9-joint q=0 visual; G/E_virtual distinct; TCP absent"));
        diagnostics.Add(
            "RESUME|AFTER_OUTER_TOOL_TIMEOUT|PREEXISTING_NATIVE_ASSETS=26");
    }

    private static void CreateMasterSkeleton(string path)
    {
        IModelDoc2 doc = NewPart();
        AddIdentityProperties(
            doc, "master_skeleton_v1_0", "NONE", "REF_EVIDENCE",
            "EVIDENCE_BOUND",
            "10_research/space_embodied_robotics/comp_prot_03_a3_geometry_only/frame_export_v0_1.yaml",
            "S", "MASTER_GEOMETRY_AND_FRAME_CONTRACT", "NONE_VISUAL_ONLY",
            "geometry_and_frame_reference_only",
            "URDF|DYNAMICS|CONTACT|FLIGHT", "FALSE", "FALSE");
        AddProperty(doc, "T_SM", "[185.25,0,0]mm;RY(+90deg)");
        AddProperty(doc, "T_MA0", "IDENTITY_GEOMETRY_ONLY");
        AddProperty(doc, "T_SB", "UNKNOWN_DISABLED");
        AddProperty(doc, "T_E_TCP", "UNKNOWN_DISABLED");
        AddProperty(doc, "TCP_CONTACT_SPATIAL_FEATURE", "ABSENT");
        AddProperty(doc, "SENSOR_RESERVED_PLACEMENT", "DESIGN_PROPOSAL");

        AddCoordinateSystem(doc, "CS_S", 0, 0, 0, 0, 0, 0);
        AddCoordinateSystem(doc, "CS_M", MountX, 0, 0, 0, Math.PI / 2.0, 0);
        AddCoordinateSystem(doc, "CS_A0", MountX, 0, 0, 0, Math.PI / 2.0, 0);
        AddCoordinateSystem(
            doc, "CS_PANEL_LEFT_ROOT", 0, BodyY / 2.0, 0, 0, 0, 0);
        AddCoordinateSystem(
            doc, "CS_PANEL_RIGHT_ROOT", 0, -BodyY / 2.0, 0, 0, 0, 0);
        AddCoordinateSystem(
            doc, "CS_SENSOR_RESERVED",
            TaskFaceX, 0.065, 0.065, 0, 0, 0);

        doc.SketchManager.Insert3DSketch(true);
        AddBoxWire(
            doc, -BodyX / 2.0, BodyX / 2.0,
            -BodyY / 2.0, BodyY / 2.0,
            -BodyZ / 2.0, BodyZ / 2.0);
        foreach (double x in new[] { -BodyX / 6.0, BodyX / 6.0 })
        {
            AddRectangleWireAtX(
                doc, x, -BodyY / 2.0, BodyY / 2.0,
                -BodyZ / 2.0, BodyZ / 2.0);
        }
        doc.SketchManager.CreateLine(
            TaskFaceX, 0, 0, MountX + 0.120, 0, 0);
        doc.SketchManager.CreateLine(
            TaskFaceX, -0.08, -0.08, TaskFaceX, 0.08, -0.08);
        doc.SketchManager.CreateLine(
            TaskFaceX, 0.08, -0.08, TaskFaceX, 0.08, 0.08);
        doc.SketchManager.CreateLine(
            TaskFaceX, 0.08, 0.08, TaskFaceX, -0.08, 0.08);
        doc.SketchManager.CreateLine(
            TaskFaceX, -0.08, 0.08, TaskFaceX, -0.08, -0.08);
        doc.SketchManager.Insert3DSketch(true);
        RenameLatestProfile(doc, "MASTER_ENVELOPE_BAYS_AND_TASK_WIRES");
        SetAppearance(doc, DarkBlue);
        SaveAndClose(doc, path);
        diagnostics.Add("MASTER_SKELETON|S_M_A0_CREATED|B_AND_TCP_ABSENT");
    }

    private static void CreateFrameStructure(string path)
    {
        IModelDoc2 doc = NewPart();
        AddIdentityProperties(
            doc, "primary_frame_structure", "primary_structure",
            "VISUAL_SHELL", "DESIGN_PROPOSAL", "A4_DESIGN_RECORD",
            "S", "SPACECRAFT_PRIMARY_STRUCTURE_VISUAL",
            "NONE_VISUAL_ONLY", "engineering_visual_only",
            "FEA|DYNAMICS|MANUFACTURING|FLIGHT", "FALSE", "FALSE");
        AddProperty(doc, "LOAD_PATH_VERIFIED", "FALSE");
        AddProperty(doc, "MATERIAL", "UNASSIGNED");
        AddProperty(doc, "RAIL_COMPLIANCE", "NOT_CLAIMED");

        double rail = 0.012;
        List<BoxCrossSection> rails = new List<BoxCrossSection>();
        foreach (double y in new[]
        {
            -BodyY / 2.0 + rail / 2.0,
            BodyY / 2.0 - rail / 2.0
        })
        {
            foreach (double z in new[]
            {
                -BodyZ / 2.0 + rail / 2.0,
                BodyZ / 2.0 - rail / 2.0
            })
            {
                rails.Add(new BoxCrossSection(y, z, rail, rail));
            }
        }
        CreateMultiBoxX(
            doc, 0, BodyX, rails, "LONGITUDINAL_MEMBERS_4X");

        double frameT = 0.006;
        double bar = 0.014;
        int ring = 0;
        foreach (double x in new[]
        {
            -BodyX / 2.0 + frameT / 2.0,
            -BodyX / 6.0,
            BodyX / 6.0,
            BodyX / 2.0 - frameT / 2.0
        })
        {
            ring++;
            CreateRingX(
                doc, x, frameT,
                BodyY, BodyZ,
                BodyY - 2 * bar, BodyZ - 2 * bar,
                "TRANSVERSE_FRAME_RING_" + ring);
        }
        SetAppearance(doc, DarkBlue);
        SaveAndClose(doc, path);
    }

    private static void CreateEquipmentDecks(string path)
    {
        IModelDoc2 doc = NewPart();
        AddIdentityProperties(
            doc, "equipment_decks_and_placeholders", "primary_structure",
            "VISUAL_SHELL", "DESIGN_PROPOSAL", "A4_DESIGN_RECORD",
            "S", "THREE_BAY_EQUIPMENT_DECKS_AND_DISPLAY_PLACEHOLDERS",
            "NONE_VISUAL_ONLY", "display_placeholder_only",
            "MASS_BUDGET|THERMAL|POWER|DYNAMICS|FLIGHT", "FALSE", "FALSE");
        AddProperty(doc, "BAY_SEQUENCE", "REAR|MIDDLE|FRONT");
        AddProperty(
            doc, "PLACEHOLDERS",
            "OBC|AI_COMPUTE|EPS_PMAD|BATTERY|REACTION_WHEELS|IMU|" +
            "COMMUNICATIONS|PROPULSION");
        AddProperty(doc, "BOM_INCLUDED", "FALSE");
        AddProperty(doc, "MATERIAL", "UNASSIGNED");

        foreach (double x in new[] { -BodyX / 6.0, BodyX / 6.0 })
        {
            CreateBoxX(
                doc, x, 0, 0, 0.003, 0.190, 0.190,
                x < 0 ? "REAR_MIDDLE_EQUIPMENT_DECK" :
                        "MIDDLE_FRONT_EQUIPMENT_DECK");
        }
        CreateMultiBoxX(
            doc, 0, 0.070,
            new List<BoxCrossSection>
            {
                new BoxCrossSection(-0.052, 0.040, 0.060, 0.050),
                new BoxCrossSection(0.052, 0.040, 0.060, 0.050),
                new BoxCrossSection(-0.052, -0.040, 0.060, 0.050),
                new BoxCrossSection(0.052, -0.040, 0.060, 0.050)
            },
            "MIDDLE_BAY_EQUIPMENT_PLACEHOLDERS");
        CreateMultiBoxX(
            doc, -0.113, 0.065,
            new List<BoxCrossSection>
            {
                new BoxCrossSection(-0.050, 0.035, 0.065, 0.050),
                new BoxCrossSection(0.050, -0.035, 0.065, 0.050)
            },
            "REAR_BAY_SERVICE_PLACEHOLDERS");
        SetAppearance(doc, LightBlue);
        SaveAndClose(doc, path);
    }

    private static void CreateExternalPanels(string path)
    {
        IModelDoc2 doc = NewPart();
        AddIdentityProperties(
            doc, "removable_external_panels", "primary_structure",
            "VISUAL_SHELL", "DESIGN_PROPOSAL", "A4_DESIGN_RECORD",
            "S", "REMOVABLE_EXTERNAL_PANEL_VISUAL",
            "NONE_VISUAL_ONLY", "engineering_visual_only",
            "THERMAL|STRUCTURAL|MANUFACTURING|FLIGHT", "FALSE", "FALSE");
        AddProperty(doc, "PANEL_REMOVABLE_DISPLAY", "TRUE");
        AddProperty(doc, "THERMAL_AUTHORITY", "FALSE");
        AddProperty(doc, "MATERIAL", "UNASSIGNED");

        double panelT = 0.003;
        double segment = 0.103;
        foreach (double x in new[] { -BodyX / 3.0, 0.0, BodyX / 3.0 })
        {
            string id = x < -0.01 ? "REAR" : (x > 0.01 ? "FRONT" : "MIDDLE");
            CreateMultiBoxX(
                doc, x, segment,
                new List<BoxCrossSection>
                {
                    new BoxCrossSection(
                        0, BodyZ / 2.0 - panelT / 2.0,
                        BodyY - 0.034, panelT),
                    new BoxCrossSection(
                        0, -BodyZ / 2.0 + panelT / 2.0,
                        BodyY - 0.034, panelT),
                    new BoxCrossSection(
                        BodyY / 2.0 - panelT / 2.0, 0,
                        panelT, BodyZ - 0.034),
                    new BoxCrossSection(
                        -BodyY / 2.0 + panelT / 2.0, 0,
                        panelT, BodyZ - 0.034)
                },
                id + "_REMOVABLE_PANELS");
        }
        SetAppearance(doc, Cyan);
        SaveAndClose(doc, path);
    }

    private static void CreateTaskFace(string path)
    {
        IModelDoc2 doc = NewPart();
        AddIdentityProperties(
            doc, "task_face_panel", "primary_structure",
            "SEMANTIC_REFERENCE", "DESIGN_PROPOSAL", "A4_DESIGN_RECORD",
            "S", "TASK_FACE_REFERENCE", "NONE_VISUAL_ONLY",
            "semantic_reference_only",
            "PERCEPTION|PLANNING|CONTACT|CONTROL|VLA|FLIGHT",
            "FALSE", "FALSE");
        AddProperty(doc, "NOT_SENSOR_FOV", "TRUE");
        AddProperty(doc, "NOT_APPROACH_TRAJECTORY", "TRUE");
        AddProperty(doc, "NOT_CAPTURE_REGION", "TRUE");
        AddProperty(doc, "PERCEPTION_RESULT", "FALSE");
        AddProperty(doc, "PLANNING_RESULT", "FALSE");
        AddProperty(doc, "VLA_IMPLEMENTED", "FALSE");
        AddProperty(doc, "AUTONOMOUS_CAPTURE", "FALSE");

        double x = TaskFaceX - 0.0015;
        double t = 0.003;
        double bar = 0.022;
        CreateRingX(
            doc, x, t,
            BodyY, BodyZ,
            BodyY - 2 * bar, BodyZ - 2 * bar,
            "TASK_FACE_FRAME");
        doc.SketchManager.Insert3DSketch(true);
        doc.SketchManager.CreateLine(
            TaskFaceX, 0, 0, TaskFaceX + 0.090, 0, 0);
        doc.SketchManager.CreateLine(
            TaskFaceX + 0.075, -0.010, 0,
            TaskFaceX + 0.090, 0, 0);
        doc.SketchManager.CreateLine(
            TaskFaceX + 0.075, 0.010, 0,
            TaskFaceX + 0.090, 0, 0);
        doc.SketchManager.Insert3DSketch(true);
        RenameLatestProfile(doc, "APPROACH_DIRECTION_REFERENCE_NOT_TRAJECTORY");
        SetAppearance(doc, Cyan);
        SaveAndClose(doc, path);
    }

    private static void CreateRailReference(string path)
    {
        IModelDoc2 doc = NewPart();
        AddIdentityProperties(
            doc, "rail_contact_reference", "primary_structure",
            "SEMANTIC_REFERENCE", "UNKNOWN_BLOCKED",
            "A4_UNKNOWN_REGISTER", "S", "RAIL_CONTACT_REFERENCE_ONLY",
            "NONE_VISUAL_ONLY", "unknown_reference_only",
            "DEPLOYER_CONFORMANCE|FLIGHT_ENVELOPE|MANUFACTURING",
            "FALSE", "FALSE");
        AddProperty(doc, "GEOMETRY_VALUE", "UNKNOWN");
        AddProperty(doc, "CONTACT_SURFACE_DEFINED", "FALSE");
        AddProperty(doc, "DEPLOYER_SELECTED", "FALSE");
        doc.SketchManager.Insert3DSketch(true);
        double hy = BodyY / 2.0;
        double hz = BodyZ / 2.0;
        foreach (double y in new[] { -hy, hy })
        {
            foreach (double z in new[] { -hz, hz })
            {
                doc.SketchManager.CreateLine(
                    -BodyX / 2.0, y, z, BodyX / 2.0, y, z);
            }
        }
        doc.SketchManager.Insert3DSketch(true);
        RenameLatestProfile(doc, "RAIL_CONTACT_UNKNOWN_WIRE_ONLY");
        SetAppearance(doc, Orange);
        SaveAndClose(doc, path);
    }

    private static void CreatePrimaryStructureAssembly(
        string framePath,
        string decksPath,
        string panelsPath,
        string taskFacePath,
        string railReferencePath,
        string path)
    {
        IModelDoc2 doc = NewAssembly();
        IAssemblyDoc assembly = (IAssemblyDoc)doc;
        AddIdentityProperties(
            doc, "primary_structure", "space_embodied_robot_v1_0",
            "VISUAL_SHELL", "DESIGN_PROPOSAL", "A4_DESIGN_RECORD",
            "S", "STRUCTURED_12U_BUS_ASSEMBLY", "NONE_VISUAL_ONLY",
            "engineering_visual_only",
            "FEA|DYNAMICS|MANUFACTURING|FLIGHT", "FALSE", "FALSE");
        AddProperty(doc, "BAY_HIERARCHY", "FRONT|MIDDLE|REAR");
        AddProperty(doc, "SINGLE_BOX_REPRESENTATION", "FALSE");
        foreach (string componentPath in new[]
        {
            framePath, decksPath, panelsPath, taskFacePath, railReferencePath
        })
        {
            AddAssemblyComponent(assembly, componentPath, Transform3.Identity());
        }
        AddWatermark(doc, GeneralWatermark);
        SaveAndClose(doc, path);
    }

    private static void CreateAdapterFromA3(string path)
    {
        string source = Path.Combine(
            projectRoot, "20_engineering", "cad",
            "Space_Embodied_Robot_CAD_V0_1", "02_Robot_Mount",
            "02_B601_Mount_Adapter.SLDPRT");
        RequireFile(source);
        int errors = 0;
        int warnings = 0;
        IModelDoc2 doc = sw.OpenDoc6(source, 1, 1, "", ref errors, ref warnings);
        if (doc == null || errors != 0)
        {
            throw new InvalidOperationException(
                "Cannot open A3 adapter source errors=" + errors);
        }
        SaveDocument(doc, path);
        AddIdentityProperties(
            doc, "robot_mount_adapter_v1_visual", "robot_mount_module",
            "VISUAL_SHELL", "DESIGN_PROPOSAL", source,
            "M", "B601_MOUNT_ADAPTER_WITH_VISUAL_PROPOSAL_FEATURES",
            "adapter_owner", "engineering_visual_only",
            "FEA|DYNAMICS|MANUFACTURING|FLIGHT", "FALSE", "FALSE");
        AddProperty(doc, "SOURCE_SHA256", Sha256(source));
        AddProperty(doc, "EVIDENCE_GEOMETRY", "PLATE_160|BOSS_D100");
        AddProperty(
            doc, "PROPOSAL_GEOMETRY",
            "FOUR_STIFFENER_RIB_VISUALS|CABLE_ROUTE_REFERENCE");
        AddProperty(doc, "CAD_MATERIAL_AUTHORITY", "FALSE");
        AddProperty(doc, "STRENGTH_VERIFIED", "FALSE");
        AddProperty(doc, "PLATE_BOSS_MASS_SEPARATE", "FALSE");

        CreateBoxZ(
            doc, 0, 0.055, -0.003, 0.145, 0.008, 0.006,
            "RIB_VISUAL_HORIZONTAL_POS");
        CreateBoxZ(
            doc, 0, -0.055, -0.003, 0.145, 0.008, 0.006,
            "RIB_VISUAL_HORIZONTAL_NEG");
        CreateBoxZ(
            doc, 0.055, 0, -0.003, 0.008, 0.145, 0.006,
            "RIB_VISUAL_VERTICAL_POS");
        CreateBoxZ(
            doc, -0.055, 0, -0.003, 0.008, 0.145, 0.006,
            "RIB_VISUAL_VERTICAL_NEG");
        doc.SketchManager.Insert3DSketch(true);
        doc.SketchManager.CreateLine(0, 0, 0, 0.060, 0, -0.012);
        doc.SketchManager.CreateLine(
            0.060, 0, -0.012, 0.074, 0, -0.020);
        doc.SketchManager.Insert3DSketch(true);
        RenameLatestProfile(doc, "CABLE_ROUTE_REFERENCE_NOT_CUT");
        SetAppearance(doc, Cyan);
        SaveAndClose(doc, path);
    }

    private static void CreateMountAssembly(string adapterPath, string path)
    {
        IModelDoc2 doc = NewAssembly();
        IAssemblyDoc assembly = (IAssemblyDoc)doc;
        AddIdentityProperties(
            doc, "robot_mount_module", "space_embodied_robot_v1_0",
            "VISUAL_SHELL", "DESIGN_PROPOSAL", "A4_DESIGN_RECORD",
            "M", "B601_MOUNT_MODULE_VISUAL", "adapter_owner",
            "engineering_visual_only",
            "FEA|DYNAMICS|MANUFACTURING|FLIGHT", "FALSE", "FALSE");
        AddAssemblyComponent(assembly, adapterPath, Transform3.Identity());
        AddProperty(doc, "T_MA0", "IDENTITY_GEOMETRY_ONLY");
        AddProperty(doc, "MASS_DOUBLE_COUNT_PROHIBITED", "TRUE");
        AddWatermark(
            doc,
            GeneralWatermark +
            "\nDESIGN PROPOSAL / NO STRENGTH OR MANUFACTURING AUTHORITY");
        SaveAndClose(doc, path);
    }

    private static void CreateB601VisualAssembly(
        UrdfData urdf,
        string urdfPath,
        string meshDir,
        string linksDir,
        string endReferencePath,
        string path)
    {
        Directory.CreateDirectory(linksDir);
        string[] linkNames =
        {
            "base_link", "link1", "link2", "link3", "link4",
            "link5", "link6", "gripper_link", "gripper_left", "gripper_right"
        };
        Dictionary<string, string> parts = new Dictionary<string, string>();
        int colorIndex = 0;
        foreach (string link in linkNames)
        {
            string sourceStl = Path.Combine(meshDir, link + ".STL");
            RequireFile(sourceStl);
            string partPath = Path.Combine(linksDir, link + "_visual.SLDPRT");
            CreateVisualLink(
                link, sourceStl, ReadBinaryStlBounds(sourceStl),
                urdf, partPath, (colorIndex++ % 2 == 0) ? DarkBlue : Cyan);
            parts[link] = partPath;
        }

        string jointOverlayPath = Path.Combine(
            Path.GetDirectoryName(path), "B601_Joint_Frame_Overlay.SLDPRT");
        CreateJointOverlay(urdf, jointOverlayPath);

        IModelDoc2 doc = NewAssembly();
        IAssemblyDoc assembly = (IAssemblyDoc)doc;
        AddIdentityProperties(
            doc, "arm_b601_visual_reconstruction", "robot_mount_module",
            "VISUAL_SHELL", "DESIGN_PROPOSAL", urdfPath,
            "A0", "B601_10_LINK_VISUAL_RECONSTRUCTION",
            "b601_urdf_owner", "engineering_visual_only",
            "DYNAMICS|MANUFACTURING|GLOBAL_COLLISION|FLIGHT",
            "FALSE", "FALSE");
        AddProperty(doc, "SOURCE_SHA256", Sha256(urdfPath));
        AddProperty(doc, "TOPOLOGY", "10_LINKS_9_JOINTS");
        AddProperty(doc, "JOINT_TYPES", "6R|1_FIXED|2_PRISMATIC");
        AddProperty(doc, "REFERENCE_POSE", "Q_ZERO");
        AddProperty(doc, "VENDOR_STEP_USED", "FALSE");
        AddProperty(doc, "NOT_VENDOR_EXACT_CAD", "TRUE");
        AddProperty(doc, "CAD_DERIVED_MASS_AUTHORITY", "FALSE");
        AddProperty(doc, "PHYSICAL_TCP", "UNKNOWN_DISABLED");

        foreach (string link in linkNames)
        {
            AddAssemblyComponent(assembly, parts[link], urdf.Transforms[link]);
        }
        AddAssemblyComponent(assembly, jointOverlayPath, Transform3.Identity());

        Transform3 eTransform = GetEVirtualTransform(urdf);
        AddAssemblyComponent(assembly, endReferencePath, eTransform);
        AddProperty(doc, "LINK_COMPONENT_COUNT", "10");
        AddProperty(doc, "SEMANTIC_OVERLAY_COMPONENT_COUNT", "2");
        AddWatermark(
            doc,
            GeneralWatermark +
            "\nSTL+URDF-DERIVED VISUAL SHELL / NOT VENDOR EXACT CAD\n" +
            "Q=0 REFERENCE ONLY / PHYSICAL TCP UNKNOWN");
        SaveDocument(doc, path);
        SaveReviewView(
            doc, "A4-VIEW-06", "06_B601_link_joint_frame_q0.bmp",
            7,
            "B601 10-link/9-joint q=0 visual; G/E_virtual distinct; TCP absent");
        SaveAndClose(doc, path);
    }

    private static void CreateVisualLink(
        string link,
        string sourceStl,
        StlBounds bounds,
        UrdfData urdf,
        string path,
        double[] color)
    {
        IModelDoc2 doc = NewPart();
        JointRecord parentJoint = urdf.Joints.FirstOrDefault(x => x.Child == link);
        string childJoints = string.Join(
            "|", urdf.Joints.Where(x => x.Parent == link)
                .Select(x => x.Name).ToArray());
        AddIdentityProperties(
            doc, "b601_" + link + "_visual", "arm_b601_visual_reconstruction",
            "VISUAL_SHELL", "DESIGN_PROPOSAL", sourceStl,
            link, "B601_LINK_VISUAL_SHELL", "b601_urdf_owner",
            "STL_URDF_DERIVED_VISUAL_ONLY",
            "DYNAMICS|MANUFACTURING|GLOBAL_COLLISION|FLIGHT",
            "FALSE", "FALSE");
        AddProperty(doc, "SOURCE_SHA256", Sha256(sourceStl));
        AddProperty(doc, "LINK_ID", link);
        AddProperty(
            doc, "PARENT_JOINT",
            parentJoint == null ? "NONE_BASE_LINK" : parentJoint.Name);
        AddProperty(doc, "CHILD_JOINT", childJoints.Length == 0 ? "NONE" : childJoints);
        AddProperty(
            doc, "REPRESENTATION_LAYERS",
            "REF_EVIDENCE|VISUAL_SHELL|PHYSICAL_RESERVED_DISABLED");
        AddProperty(doc, "PHYSICAL_RESERVED_STATE", "UNKNOWN_BLOCKED_NOT_MODELED");
        AddProperty(
            doc, "VISUAL_ENVELOPE_DEVIATION",
            "INSCRIBED_PARAMETRIC_SHELL_WITHIN_SOURCE_STL_AABB");
        AddProperty(doc, "NOT_VENDOR_EXACT_CAD", "TRUE");
        AddProperty(doc, "CAD_MATERIAL_AUTHORITY", "FALSE");
        AddProperty(doc, "CONTACT_GEOMETRY_ACTIVE", "FALSE");
        AddProperty(doc, "SOURCE_AABB_MIN_M", Format(bounds.Min));
        AddProperty(doc, "SOURCE_AABB_MAX_M", Format(bounds.Max));

        doc.SketchManager.Insert3DSketch(true);
        AddBoxWire(
            doc,
            bounds.Min[0], bounds.Max[0],
            bounds.Min[1], bounds.Max[1],
            bounds.Min[2], bounds.Max[2]);
        doc.SketchManager.Insert3DSketch(true);
        RenameLatestProfile(doc, "REF_EVIDENCE_AABB_" + link);

        double cx = 0.5 * (bounds.Min[0] + bounds.Max[0]);
        double cy = 0.5 * (bounds.Min[1] + bounds.Max[1]);
        double cz = 0.5 * (bounds.Min[2] + bounds.Max[2]);
        double sx = bounds.Max[0] - bounds.Min[0];
        double sy = bounds.Max[1] - bounds.Min[1];
        double sz = bounds.Max[2] - bounds.Min[2];

        if (link == "base_link")
        {
            CreateCylinderZ(
                doc, cx, cy, cz, 0.43 * Math.Min(sx, sy), 0.84 * sz,
                "VISUAL_SHELL_BASE_HOUSING");
            CreateCylinderZ(
                doc, cx, cy, bounds.Min[2] + 0.08 * sz,
                0.48 * Math.Min(sx, sy), 0.16 * sz,
                "VISUAL_SHELL_BASE_COLLAR");
        }
        else if (link == "link1" || link == "link5" || link == "link6")
        {
            double radius = 0.40 * Math.Min(sx, sy);
            CreateCylinderZ(
                doc, cx, cy, cz, radius, 0.76 * sz,
                "VISUAL_SHELL_CORE_" + link);
            CreateCylinderZ(
                doc, cx, cy, bounds.Min[2] + 0.08 * sz,
                Math.Min(0.49 * Math.Min(sx, sy), radius * 1.20),
                0.16 * sz, "VISUAL_SHELL_COLLAR_A_" + link);
            CreateCylinderZ(
                doc, cx, cy, bounds.Max[2] - 0.08 * sz,
                Math.Min(0.49 * Math.Min(sx, sy), radius * 1.20),
                0.16 * sz, "VISUAL_SHELL_COLLAR_B_" + link);
        }
        else if (link == "link2" || link == "link3" || link == "link4")
        {
            double radius = 0.40 * Math.Min(sy, sz);
            CreateCylinderX(
                doc, cx, cy, cz, radius, 0.78 * sx,
                "VISUAL_SHELL_CORE_" + link);
            CreateCylinderX(
                doc, bounds.Min[0] + 0.09 * sx, cy, cz,
                Math.Min(0.49 * Math.Min(sy, sz), radius * 1.25),
                0.18 * sx, "VISUAL_SHELL_COLLAR_A_" + link);
            CreateCylinderX(
                doc, bounds.Max[0] - 0.09 * sx, cy, cz,
                Math.Min(0.49 * Math.Min(sy, sz), radius * 1.25),
                0.18 * sx, "VISUAL_SHELL_COLLAR_B_" + link);
        }
        else if (link == "gripper_link")
        {
            CreateBoxX(
                doc, cx, cy, cz, 0.78 * sx, 0.72 * sy, 0.72 * sz,
                "VISUAL_SHELL_GRIPPER_HOUSING");
            CreateCylinderZ(
                doc, cx, cy, cz, 0.30 * Math.Min(sx, sy), 0.78 * sz,
                "VISUAL_SHELL_GRIPPER_JOINT_COVER");
        }
        else
        {
            CreateBoxX(
                doc, cx, cy, cz, 0.78 * sx, 0.42 * sy, 0.66 * sz,
                "VISUAL_SHELL_" + link + "_FINGER");
            CreateBoxX(
                doc, bounds.Min[0] + 0.12 * sx, cy, cz,
                0.24 * sx, 0.58 * sy, 0.78 * sz,
                "VISUAL_SHELL_" + link + "_PAD_VISUAL");
            AddProperty(doc, "PAD_IS_CONTACT_GEOMETRY", "FALSE");
        }
        AddCoordinateSystem(doc, "CS_" + link, 0, 0, 0, 0, 0, 0);
        SetAppearance(doc, color);
        SaveAndClose(doc, path);
    }

    private static void CreateJointOverlay(UrdfData urdf, string path)
    {
        IModelDoc2 doc = NewPart();
        AddIdentityProperties(
            doc, "b601_joint_frame_overlay", "arm_b601_visual_reconstruction",
            "SEMANTIC_REFERENCE", "DESIGN_PROPOSAL", urdf.Path,
            "A0", "JOINT_AXIS_AND_FRAME_REVIEW_OVERLAY",
            "NONE_VISUAL_ONLY", "review_overlay_only",
            "DYNAMICS|CONTROL|MANUFACTURING|FLIGHT", "FALSE", "FALSE");
        AddProperty(doc, "JOINT_COUNT", urdf.Joints.Count.ToString());
        AddProperty(doc, "AXIS_AUTHORITY", "ACCEPTED_URDF");
        doc.SketchManager.Insert3DSketch(true);
        foreach (JointRecord joint in urdf.Joints)
        {
            Transform3 t = urdf.Transforms[joint.Child];
            double[] direction = t.Rotate(joint.Axis);
            double length = 0.055;
            double[] a =
            {
                t.T[0] - 0.5 * length * direction[0],
                t.T[1] - 0.5 * length * direction[1],
                t.T[2] - 0.5 * length * direction[2]
            };
            double[] b =
            {
                t.T[0] + 0.5 * length * direction[0],
                t.T[1] + 0.5 * length * direction[1],
                t.T[2] + 0.5 * length * direction[2]
            };
            doc.SketchManager.CreateLine(
                a[0], a[1], a[2], b[0], b[1], b[2]);
        }
        doc.SketchManager.Insert3DSketch(true);
        RenameLatestProfile(doc, "URDF_JOINT_AXIS_OVERLAY_Q0");
        SetAppearance(doc, Orange);
        SaveAndClose(doc, path);
    }

    private static void CreateEndEffectorReference(string path)
    {
        IModelDoc2 doc = NewPart();
        AddIdentityProperties(
            doc, "e_virtual_reference", "arm_b601_visual_reconstruction",
            "SEMANTIC_REFERENCE", "DESIGN_PROPOSAL",
            "10_research/space_embodied_robotics/comp_prot_03_a3_g0_evidence_closure/frame_tree_v2_candidate.yaml",
            "E_virtual", "VIRTUAL_TASK_DATUM", "NONE_VISUAL_ONLY",
            "interface_level_0_reference_only",
            "CONTACT|CONTROL|SAFE|VLA|MANUFACTURING", "FALSE", "FALSE");
        AddProperty(doc, "FRAME_ROLE", "VIRTUAL_TASK_DATUM");
        AddProperty(doc, "PHYSICAL_TCP", "FALSE");
        AddProperty(doc, "T_E_TCP", "UNKNOWN_DISABLED");
        AddProperty(doc, "CONTACT_GEOMETRY_ACTIVE", "FALSE");
        AddProperty(doc, "INTERFACE_LEVEL", "0_REFERENCE_ONLY");
        AddProperty(doc, "COMMAND_EMITTED", "FALSE");
        AddProperty(doc, "TCP_CONTACT_SPATIAL_FEATURE", "ABSENT");
        AddCoordinateSystem(doc, "CS_E_virtual", 0, 0, 0, 0, 0, 0);
        AddCoordinateSystem(
            doc, "CS_G", 0, 0, 0, 0, -Math.PI / 2.0, 0);
        doc.SketchManager.Insert3DSketch(true);
        AddRectangleWireAtX(doc, 0, -0.040, 0.040, -0.040, 0.040);
        doc.SketchManager.CreateLine(0, 0, 0, 0.070, 0, 0);
        doc.SketchManager.Insert3DSketch(true);
        RenameLatestProfile(doc, "E_VIRTUAL_REFERENCE_PLATE_WIRE");
        SetAppearance(doc, Orange);
        SaveAndClose(doc, path);
    }

    private static void CreateSolarWing(string path, bool left)
    {
        IModelDoc2 doc = NewPart();
        string side = left ? "LEFT" : "RIGHT";
        AddIdentityProperties(
            doc, "solar_panel_" + side.ToLowerInvariant(),
            "space_embodied_robot_v1_0", "REF_EVIDENCE",
            "EVIDENCE_BOUND",
            "20_engineering/config/geometry/flexible_appendage_v1.yaml",
            left ? "F_L" : "F_R",
            side + "_SOLAR_WING_DISPLAY", "servicer_split_owner",
            "deployed_reference_plus_display_proposals",
            "DEPLOYMENT_DYNAMICS|GLOBAL_COLLISION|FLIGHT", "FALSE", "FALSE");
        AddProperty(doc, "DEPLOYED_REFERENCE", "EVIDENCE_BOUND");
        AddProperty(doc, "STOWED_DISPLAY", "DESIGN_PROPOSAL");
        AddProperty(doc, "SAFE_DISPLAY", "DESIGN_PROPOSAL");
        AddProperty(doc, "HINGE_HARDWARE", "UNKNOWN");
        AddProperty(doc, "LOCK_RELEASE", "UNKNOWN");
        AddProperty(doc, "DEPLOYMENT_VERIFIED", "FALSE");
        AddProperty(doc, "NON_FLIGHT_DISPLAY", "TRUE");
        double sign = left ? 1.0 : -1.0;
        double gap = 0.004;
        double tile = (PanelSpan - 2.0 * gap) / 3.0;
        for (int i = 0; i < 3; i++)
        {
            double distance = i * (tile + gap) + tile / 2.0;
            CreateBoxZ(
                doc, 0, sign * distance, 0,
                PanelChord, tile, PanelThickness,
                side + "_PANEL_TILE_" + (i + 1));
        }
        CreateCylinderX(
            doc, 0, 0, 0, 0.008, PanelChord,
            side + "_HINGE_REFERENCE_VISUAL");
        SetAppearance(doc, DarkBlue);
        SaveAndClose(doc, path);
    }

    private static void CreateSensorReference(string path)
    {
        IModelDoc2 doc = NewPart();
        AddIdentityProperties(
            doc, "sensor_semantic_reference", "front_task_bay",
            "SEMANTIC_REFERENCE", "UNKNOWN_BLOCKED",
            "A4_SENSOR_UNKNOWN_REGISTER", "CS_SENSOR_RESERVED",
            "SENSOR_MOUNT_AND_OBSERVATION_REQUIREMENT_REFERENCE",
            "NONE_VISUAL_ONLY", "semantic_reference_only",
            "PERCEPTION|FOV_VALIDATION|MASS_BUDGET|THERMAL|POWER|VLA",
            "FALSE", "FALSE");
        AddProperty(doc, "IS_HARDWARE", "FALSE");
        AddProperty(doc, "IS_OPTICAL_FRAME", "FALSE");
        AddProperty(doc, "FOV_DEFINED", "FALSE");
        AddProperty(doc, "FOV_CALIBRATED", "FALSE");
        AddProperty(doc, "PERCEPTION_IMPLEMENTED", "FALSE");
        AddProperty(doc, "OBSERVATION_VALIDATED", "FALSE");
        AddProperty(doc, "BOM_INCLUDED", "FALSE");
        AddProperty(doc, "SENSOR_MODEL", "UNKNOWN");
        AddProperty(doc, "CALIBRATION_STATE", "UNKNOWN");
        AddProperty(doc, "CAMERA_FOV_REFERENCE", "LABEL_ONLY_NO_NUMERIC_CONE");
        AddCoordinateSystem(
            doc, "CS_SENSOR_RESERVED", 0, 0, 0, 0, 0, 0);
        doc.SketchManager.Insert3DSketch(true);
        AddRectangleWireAtX(doc, 0, -0.025, 0.025, -0.020, 0.020);
        doc.SketchManager.CreateLine(0, 0, 0, 0.060, 0, 0);
        doc.SketchManager.Insert3DSketch(true);
        RenameLatestProfile(doc, "SENSOR_MOUNT_REFERENCE_NO_HARDWARE_NO_FOV");
        SetAppearance(doc, Orange);
        SaveAndClose(doc, path);
    }

    private static void CreateRearService(string path)
    {
        IModelDoc2 doc = NewPart();
        AddIdentityProperties(
            doc, "rear_service_visual", "rear_service_bay",
            "VISUAL_SHELL", "DESIGN_PROPOSAL", "A4_DESIGN_RECORD",
            "S", "REAR_SERVICE_DISPLAY_PLACEHOLDER",
            "NONE_VISUAL_ONLY", "display_placeholder_only",
            "PROPULSION|RF|THERMAL|POWER|FLIGHT", "FALSE", "FALSE");
        AddProperty(
            doc, "PLACEHOLDERS",
            "COMMUNICATIONS|ANTENNA|PROPULSION|THERMAL|DEBUG_INTERFACE");
        AddProperty(doc, "THRUST_DEFINED", "FALSE");
        AddProperty(doc, "ANTENNA_GAIN_DEFINED", "FALSE");
        AddProperty(doc, "THERMAL_MODEL_DEFINED", "FALSE");
        CreateCylinderX(
            doc, -BodyX / 2.0 - 0.012, 0, 0,
            0.050, 0.024, "REAR_SERVICE_CENTRAL_REFERENCE");
        foreach (double y in new[] { -0.065, 0.065 })
        {
            foreach (double z in new[] { -0.065, 0.065 })
            {
                CreateCylinderX(
                    doc, -BodyX / 2.0 - 0.010, y, z,
                    0.012, 0.020, "REAR_SERVICE_PORT_" +
                    (y > 0 ? "P" : "N") + (z > 0 ? "P" : "N"));
            }
        }
        SetAppearance(doc, Gray);
        SaveAndClose(doc, path);
    }

    private static void CreateTopAssembly(
        string skeletonPath,
        string primaryAssemblyPath,
        string mountAssemblyPath,
        string b601AssemblyPath,
        string panelLeftPath,
        string panelRightPath,
        string sensorPath,
        string rearServicePath,
        string path)
    {
        IModelDoc2 doc = NewAssembly();
        IAssemblyDoc assembly = (IAssemblyDoc)doc;
        AddIdentityProperties(
            doc, "space_embodied_robot_v1_0", "NONE",
            "VISUAL_SHELL", "DESIGN_PROPOSAL", "A4_B1_INPUT_MANIFEST",
            "S", "ENGINEERING_VISUAL_TOP_ASSEMBLY",
            "NONE_VISUAL_ONLY", ClaimLimit,
            "DYNAMICS|CONTACT|MANUFACTURING|FLIGHT|VLA",
            "FALSE", "FALSE");
        AddProperty(doc, "ASSEMBLY_ID", "SPACE_EMBODIED_ROBOT_CAD_V1_0");
        AddProperty(doc, "T_SM", "[185.25,0,0]mm;RY(+90deg)");
        AddProperty(doc, "T_SB", "UNKNOWN_DISABLED");
        AddProperty(doc, "PHYSICAL_TCP", "UNKNOWN_DISABLED");
        AddProperty(doc, "TARGET_IN_ACTIVE_ASSEMBLY", "FALSE");
        AddProperty(doc, "SENSOR_HARDWARE", "FALSE");
        AddProperty(doc, "VENDOR_STEP_USED", "FALSE");
        AddProperty(doc, "CAD_DERIVED_MASS_AUTHORITY", "FALSE");
        AddProperty(doc, "CONFIGURATION", "DEPLOYED_REFERENCE_Q0");

        IComponent2 skeleton = AddAssemblyComponent(
            assembly, skeletonPath, Transform3.Identity());
        skeleton.Visible = 0;
        AddAssemblyComponent(
            assembly, primaryAssemblyPath, Transform3.Identity());
        Transform3 tSm = TSm();
        AddAssemblyComponent(assembly, mountAssemblyPath, tSm);
        AddAssemblyComponent(assembly, b601AssemblyPath, tSm);
        AddAssemblyComponent(
            assembly, panelLeftPath,
            Transform3.Translate(0, BodyY / 2.0, 0));
        AddAssemblyComponent(
            assembly, panelRightPath,
            Transform3.Translate(0, -BodyY / 2.0, 0));
        AddAssemblyComponent(
            assembly, sensorPath,
            Transform3.Translate(TaskFaceX, 0.065, 0.065));
        AddAssemblyComponent(
            assembly, rearServicePath, Transform3.Identity());
        AddWatermark(doc, GeneralWatermark);
        SaveDocument(doc, path);
        doc.EditRebuild3();
        SaveDocument(doc, path);

        SaveReviewView(
            doc, "A4-VIEW-01", "01_whole_vehicle_isometric.bmp", 7,
            "Structured 12U + B601 + deployed panel reference; q=0");
        SaveReviewView(
            doc, "A4-VIEW-02-FRONT", "02a_front_orthographic.bmp", 1,
            "Front orthographic; task face and mount");
        SaveReviewView(
            doc, "A4-VIEW-02-TOP", "02b_top_orthographic.bmp", 5,
            "Top orthographic; deployed panel reference");
        SaveReviewView(
            doc, "A4-VIEW-02-SIDE", "02c_side_orthographic.bmp", 4,
            "Side orthographic; three-bay structure");
        SaveReviewView(
            doc, "A4-VIEW-07", "07_solar_wings_deployed_reference.bmp", 5,
            "F_L/F_R deployed reference; no deployment validation");
        SaveReviewView(
            doc, "A4-VIEW-09", "09_evidence_state_colored_isometric.bmp", 7,
            "Dark blue bound / cyan proposal / orange unknown / gray scene");

        InterferenceDetectionMgr manager =
            assembly.InterferenceDetectionManager;
        manager.TreatCoincidenceAsInterference = false;
        manager.TreatSubAssembliesAsComponents = true;
        manager.IgnoreHiddenBodies = true;
        object interferences = manager.GetInterferences();
        int count = manager.GetInterferenceCount();
        diagnostics.Add(
            "STATIC_INTERFERENCE|DEPLOYED_REFERENCE_Q0_ONLY|COUNT=" + count +
            "|NOT_GLOBAL_COLLISION_SAFETY");
        if (interferences is object[])
        {
            diagnostics.Add(
                "STATIC_INTERFERENCE_ITEMS|" +
                ((object[])interferences).Length);
        }
        manager.Done();
        SaveAndClose(doc, path);
    }

    private static void CreateExplodedReviewAssembly(
        string primaryAssemblyPath,
        string mountAssemblyPath,
        string b601AssemblyPath,
        string panelLeftPath,
        string panelRightPath,
        string sensorPath,
        string rearServicePath,
        string path)
    {
        IModelDoc2 doc = NewAssembly();
        IAssemblyDoc assembly = (IAssemblyDoc)doc;
        AddReviewAssemblyProperties(
            doc, "review_exploded_v1_0", "EXPLODED_HIERARCHY_REVIEW");
        AddAssemblyComponent(
            assembly, primaryAssemblyPath, Transform3.Identity());
        AddAssemblyComponent(
            assembly, mountAssemblyPath,
            Transform3.Multiply(Transform3.Translate(0.28, 0, 0), TSm()));
        AddAssemblyComponent(
            assembly, b601AssemblyPath,
            Transform3.Multiply(Transform3.Translate(0.55, 0, 0), TSm()));
        AddAssemblyComponent(
            assembly, panelLeftPath,
            Transform3.Translate(0, BodyY / 2.0 + 0.22, 0));
        AddAssemblyComponent(
            assembly, panelRightPath,
            Transform3.Translate(0, -BodyY / 2.0 - 0.22, 0));
        AddAssemblyComponent(
            assembly, sensorPath,
            Transform3.Translate(TaskFaceX + 0.10, 0.15, 0.12));
        AddAssemblyComponent(
            assembly, rearServicePath, Transform3.Translate(-0.22, 0, 0));
        AddWatermark(
            doc, GeneralWatermark +
            "\nREVIEW-ONLY EXPLODED REPRESENTATION / NOT MANUFACTURING BOM");
        SaveDocument(doc, path);
        SaveReviewView(
            doc, "A4-VIEW-03", "03_exploded_hierarchy_review.bmp", 7,
            "Review-only exploded hierarchy; component IDs in manifest");
        SaveAndClose(doc, path);
    }

    private static void CreateSectionReviewAssembly(
        string framePath,
        string decksPath,
        string taskFacePath,
        string railReferencePath,
        string mountAssemblyPath,
        string b601AssemblyPath,
        string panelLeftPath,
        string panelRightPath,
        string sensorPath,
        string rearServicePath,
        string path)
    {
        IModelDoc2 doc = NewAssembly();
        IAssemblyDoc assembly = (IAssemblyDoc)doc;
        AddReviewAssemblyProperties(
            doc, "review_three_bay_section_v1_0",
            "THREE_BAY_CUTAWAY_REVIEW");
        foreach (string componentPath in new[]
        {
            framePath, decksPath, taskFacePath, railReferencePath
        })
        {
            AddAssemblyComponent(assembly, componentPath, Transform3.Identity());
        }
        AddAssemblyComponent(assembly, mountAssemblyPath, TSm());
        AddAssemblyComponent(assembly, b601AssemblyPath, TSm());
        AddAssemblyComponent(
            assembly, panelLeftPath,
            Transform3.Translate(0, BodyY / 2.0, 0));
        AddAssemblyComponent(
            assembly, panelRightPath,
            Transform3.Translate(0, -BodyY / 2.0, 0));
        AddAssemblyComponent(
            assembly, sensorPath,
            Transform3.Translate(TaskFaceX, 0.065, 0.065));
        AddAssemblyComponent(
            assembly, rearServicePath, Transform3.Identity());
        AddWatermark(
            doc, GeneralWatermark +
            "\nCUTAWAY REVIEW / EQUIPMENT OBJECTS ARE DISPLAY PLACEHOLDERS");
        SaveDocument(doc, path);
        SaveReviewView(
            doc, "A4-VIEW-04", "04_three_bay_cutaway_review.bmp", 7,
            "Front/middle/rear bay cutaway; external panels omitted");
        SaveAndClose(doc, path);
    }

    private static void CreateSafeDisplayReviewAssembly(
        string primaryAssemblyPath,
        string mountAssemblyPath,
        string b601AssemblyPath,
        string panelLeftPath,
        string panelRightPath,
        string sensorPath,
        string rearServicePath,
        string path)
    {
        IModelDoc2 doc = NewAssembly();
        IAssemblyDoc assembly = (IAssemblyDoc)doc;
        AddReviewAssemblyProperties(
            doc, "review_safe_display_v1_0",
            "SAFE_DISPLAY_PROPOSAL_REVIEW");
        AddAssemblyComponent(
            assembly, primaryAssemblyPath, Transform3.Identity());
        AddAssemblyComponent(assembly, mountAssemblyPath, TSm());
        AddAssemblyComponent(assembly, b601AssemblyPath, TSm());
        AddAssemblyComponent(
            assembly, panelLeftPath,
            Transform3.Multiply(
                Transform3.Translate(0, BodyY / 2.0, 0),
                Transform3.RotationX(Math.PI / 2.0)));
        AddAssemblyComponent(
            assembly, panelRightPath,
            Transform3.Multiply(
                Transform3.Translate(0, -BodyY / 2.0, 0),
                Transform3.RotationX(-Math.PI / 2.0)));
        AddAssemblyComponent(
            assembly, sensorPath,
            Transform3.Translate(TaskFaceX, 0.065, 0.065));
        AddAssemblyComponent(
            assembly, rearServicePath, Transform3.Identity());
        AddProperty(doc, "PANEL_CONFIGURATION", "SAFE_DISPLAY_PROPOSAL");
        AddProperty(doc, "FLIGHT_CONFIGURATION", "FALSE");
        AddWatermark(
            doc, GeneralWatermark +
            "\nDISPLAY CONFIGURATION / NO DEPLOYMENT OR LAUNCH-COMPLIANCE CLAIM");
        SaveDocument(doc, path);
        SaveReviewView(
            doc, "A4-VIEW-08", "08_safe_display_proposal.bmp", 7,
            "Safe display proposal; hinge/lock/deployment remain unknown");
        SaveAndClose(doc, path);
    }

    private static void CreateTargetReference(string path)
    {
        IModelDoc2 doc = NewPart();
        AddIdentityProperties(
            doc, "target_scene_reference", "independent_target_scene",
            "SCENE_REFERENCE", "EXCLUDED", "A4_SCENE_REFERENCE",
            "TARGET_SCENE", "NONCOOPERATIVE_TARGET_SCENE_REFERENCE",
            "NONE_VISUAL_ONLY", "scene_reference_only",
            "CONTACT|RIGID_LOCK|CAPTURE|CONTROL|VLA|FLIGHT",
            "FALSE", "FALSE");
        AddProperty(doc, "ACTIVE_ASSEMBLY_MEMBER", "FALSE");
        AddProperty(doc, "FIXED_MATE", "FALSE");
        AddProperty(doc, "CONTACT_ACTIVE", "FALSE");
        AddProperty(doc, "RIGID_LOCK", "FALSE");
        AddProperty(doc, "CAPTURE_STATE", "NOT_MODELED");
        AddProperty(doc, "AUTONOMOUS_CAPTURE", "FALSE");
        CreateCylinderX(
            doc, 0, 0, 0, 0.115, 0.260,
            "TARGET_CYLINDRICAL_STAGE_REFERENCE");
        CreateCylinderX(
            doc, -0.120, 0, 0, 0.132, 0.020,
            "TARGET_REAR_RING_REFERENCE");
        CreateCylinderX(
            doc, 0.120, 0, 0, 0.132, 0.020,
            "TARGET_FRONT_RING_REFERENCE");
        SetAppearance(doc, Gray);
        SaveAndClose(doc, path);
    }

    private static void CreateTargetScene(
        string servicerAssemblyPath,
        string targetPath,
        string path)
    {
        IModelDoc2 doc = NewAssembly();
        IAssemblyDoc assembly = (IAssemblyDoc)doc;
        AddIdentityProperties(
            doc, "independent_target_scene", "NONE",
            "SCENE_REFERENCE", "EXCLUDED", "A4_SCENE_REFERENCE",
            "SCENE", "INDEPENDENT_TARGET_SCENE_REVIEW",
            "NONE_VISUAL_ONLY", "scene_reference_only",
            "CONTACT|RIGID_LOCK|CAPTURE|CONTROL|VLA", "FALSE", "FALSE");
        AddProperty(doc, "SERVICER_AND_TARGET_RELATION", "INDEPENDENT_NO_MATES");
        AddProperty(doc, "CONTACT_ACTIVE", "FALSE");
        AddProperty(doc, "AUTONOMOUS_CAPTURE", "FALSE");
        AddAssemblyComponent(
            assembly, servicerAssemblyPath, Transform3.Identity());
        AddAssemblyComponent(
            assembly, targetPath, Transform3.Translate(1.15, 0, 0));
        AddWatermark(
            doc, GeneralWatermark +
            "\nNO CONTACT / NO AUTONOMOUS CAPTURE CLAIM");
        SaveDocument(doc, path);
        SaveReviewView(
            doc, "A4-VIEW-10", "10_independent_target_scene.bmp", 7,
            "Independent target scene; no mate, contact, lock or capture state");
        SaveAndClose(doc, path);
    }

    private static void AddReviewAssemblyProperties(
        IModelDoc2 doc, string objectId, string role)
    {
        AddIdentityProperties(
            doc, objectId, "space_embodied_robot_v1_0",
            "SEMANTIC_REFERENCE", "DESIGN_PROPOSAL",
            "A4_REVIEW_RECORD", "REVIEW_SCENE", role,
            "NONE_VISUAL_ONLY", "review_only",
            "DYNAMICS|CONTACT|MANUFACTURING|FLIGHT", "FALSE", "FALSE");
        AddProperty(doc, "ACTIVE_ENGINEERING_ASSEMBLY", "FALSE");
    }

    private static void SaveReviewView(
        IModelDoc2 doc,
        string id,
        string fileName,
        int standardView,
        string caption)
    {
        doc.ShowNamedView2("", standardView);
        doc.ViewDisplayShaded();
        doc.ViewZoomtofit2();
        doc.GraphicsRedraw2();
        string path = Path.Combine(evidenceDir, fileName);
        bool ok = doc.SaveBMP(path, 1800, 1100);
        diagnostics.Add("VIEW|" + id + "|" + (ok ? "PASS" : "FAIL") +
                        "|" + fileName);
        if (!ok)
        {
            throw new InvalidOperationException("Review view export failed: " + id);
        }
        generatedFiles.Add(path);
        views.Add(new ViewRecord(id, fileName, caption));
    }

    private static void WriteViewManifest()
    {
        StringBuilder csv = new StringBuilder();
        csv.AppendLine("view_id,file,caption,watermark_scope");
        foreach (ViewRecord view in views)
        {
            csv.AppendLine(
                Csv(view.Id) + "," + Csv(view.File) + "," + Csv(view.Caption) +
                "," + Csv("ENGINEERING_VISUAL_NON_FLIGHT_NO_DYNAMICS"));
        }
        string path = Path.Combine(evidenceDir, "review_view_manifest.csv");
        File.WriteAllText(path, csv.ToString(), new UTF8Encoding(false));
        generatedFiles.Add(path);
    }

    private static void WriteComponentManifest()
    {
        StringBuilder csv = new StringBuilder();
        csv.AppendLine("relative_path,bytes,sha256,type");
        foreach (string path in generatedFiles
            .Where(x => x.EndsWith(".SLDPRT", StringComparison.OrdinalIgnoreCase) ||
                        x.EndsWith(".SLDASM", StringComparison.OrdinalIgnoreCase))
            .Distinct(StringComparer.OrdinalIgnoreCase)
            .OrderBy(x => x, StringComparer.OrdinalIgnoreCase))
        {
            FileInfo info = new FileInfo(path);
            csv.AppendLine(
                Csv(RelativeToCadRoot(path)) + "," +
                info.Length.ToString(CultureInfo.InvariantCulture) + "," +
                Sha256(path) + "," +
                (path.EndsWith(".SLDPRT", StringComparison.OrdinalIgnoreCase)
                    ? "PART" : "ASSEMBLY"));
        }
        string manifest = Path.Combine(evidenceDir, "native_component_manifest.csv");
        File.WriteAllText(manifest, csv.ToString(), new UTF8Encoding(false));
        generatedFiles.Add(manifest);
    }

    private static void AddIdentityProperties(
        IModelDoc2 doc,
        string objectId,
        string parentId,
        string layer,
        string evidenceState,
        string sourceReference,
        string frameId,
        string semanticRole,
        string massOwner,
        string claim,
        string blockedConsumers,
        string manufacturingAuthority,
        string executionAuthority)
    {
        AddProperty(doc, "STATUS", Status);
        AddProperty(doc, "PROFILE", Profile);
        AddProperty(doc, "DESIGN_CLASS", "ENGINEERING_VISUAL_ONLY");
        AddProperty(doc, "OBJECT_ID", objectId);
        AddProperty(doc, "PARENT_ID", parentId);
        AddProperty(doc, "REPRESENTATION_LAYER", layer);
        AddProperty(doc, "EVIDENCE_STATE", evidenceState);
        AddProperty(doc, "SOURCE_REFERENCE", sourceReference);
        AddProperty(
            doc, "SOURCE_SHA256",
            File.Exists(Path.Combine(projectRoot, sourceReference))
                ? Sha256(Path.Combine(projectRoot, sourceReference))
                : (File.Exists(sourceReference) ? Sha256(sourceReference)
                                                : "A4_DESIGN_RECORD"));
        AddProperty(doc, "FRAME_ID", frameId);
        AddProperty(doc, "SEMANTIC_ROLE", semanticRole);
        AddProperty(doc, "MASS_OWNER", massOwner);
        AddProperty(doc, "MASS_CONTRIBUTION", "FALSE_CAD_VISUAL_ONLY");
        AddProperty(doc, "NO_DYNAMICS_USE", "TRUE");
        AddProperty(doc, "CLAIM_LIMIT", claim);
        AddProperty(doc, "BLOCKED_CONSUMERS", blockedConsumers);
        AddProperty(doc, "MANUFACTURING_AUTHORITY", manufacturingAuthority);
        AddProperty(doc, "EXECUTION_AUTHORITY", executionAuthority);
        AddProperty(doc, "TARGET_INCLUDED", "FALSE");
        AddProperty(doc, "VENDOR_STEP_USED", "FALSE");
        AddProperty(doc, "CREATED_ON", "2026-07-23");
    }

    private static void AddProperty(
        IModelDoc2 doc, string name, string value)
    {
        CustomPropertyManager manager =
            doc.Extension.CustomPropertyManager[""];
        manager.Add3(name, 30, value, 2);
    }

    private static void AddWatermark(IModelDoc2 doc, string text)
    {
        try
        {
            object noteObject = doc.InsertNote(text);
            INote note = noteObject as INote;
            if (note != null)
            {
                note.WatermarkNote = true;
                note.WatermarkBehindGeometry = true;
                note.WatermarkTransparencyLevel = 0.78;
                diagnostics.Add("WATERMARK|" + doc.GetTitle() + "|PASS");
            }
            else
            {
                diagnostics.Add("WATERMARK|" + doc.GetTitle() + "|NOTE_NULL");
            }
        }
        catch (Exception ex)
        {
            diagnostics.Add(
                "WATERMARK|" + doc.GetTitle() + "|WARN|" + ex.GetType().Name);
        }
    }

    private static void SetAppearance(IModelDoc2 doc, double[] values)
    {
        doc.MaterialPropertyValues = values;
    }

    private static void AddCoordinateSystem(
        IModelDoc2 doc,
        string name,
        double x,
        double y,
        double z,
        double roll,
        double pitch,
        double yaw)
    {
        IFeature feature =
            doc.FeatureManager.CreateCoordinateSystemUsingNumericalValues(
                true, x, y, z, true, roll, pitch, yaw);
        if (feature == null)
        {
            throw new InvalidOperationException(
                "Coordinate system creation failed: " + name);
        }
        feature.Name = name;
    }

    private static void CreateBoxX(
        IModelDoc2 doc,
        double centerX,
        double centerY,
        double centerZ,
        double sizeX,
        double sizeY,
        double sizeZ,
        string name)
    {
        string plane = Math.Abs(centerX) < 1e-12
            ? "Right"
            : CreateOffsetPlane(
                doc, "Right", centerX, "PLANE_" + name + "_X").Name;
        CreateCenteredBoxOnSelectedPlane(
            doc, plane, -centerZ, centerY,
            sizeZ, sizeY, sizeX / 2.0, name);
    }

    private static void CreateMultiBoxX(
        IModelDoc2 doc,
        double centerX,
        double sizeX,
        IList<BoxCrossSection> boxes,
        string name)
    {
        string plane = Math.Abs(centerX) < 1e-12
            ? "Right"
            : CreateOffsetPlane(
                doc, "Right", centerX, "PLANE_" + name + "_X").Name;
        SelectPlane(doc, plane);
        doc.SketchManager.InsertSketch(true);
        doc.SketchManager.AddToDB = true;
        try
        {
            foreach (BoxCrossSection box in boxes)
            {
                double centerU = -box.CenterZ;
                double centerV = box.CenterY;
                double sizeU = box.SizeZ;
                double sizeV = box.SizeY;
                double u0 = centerU - sizeU / 2.0;
                double u1 = centerU + sizeU / 2.0;
                double v0 = centerV - sizeV / 2.0;
                double v1 = centerV + sizeV / 2.0;
                doc.SketchManager.CreateLine(u0, v0, 0, u1, v0, 0);
                doc.SketchManager.CreateLine(u1, v0, 0, u1, v1, 0);
                doc.SketchManager.CreateLine(u1, v1, 0, u0, v1, 0);
                doc.SketchManager.CreateLine(u0, v1, 0, u0, v0, 0);
            }
        }
        finally
        {
            doc.SketchManager.AddToDB = false;
        }
        doc.SketchManager.InsertSketch(true);
        RenameLatestProfile(doc, name + "_SKETCH");
        IFeature feature = doc.FeatureManager.FeatureExtrusion3(
            false, false, false, 0, 0,
            sizeX / 2.0, sizeX / 2.0,
            false, false, false, false,
            0, 0, false, false, false, false,
            true, true, true, 0, 0, false);
        if (feature == null)
        {
            throw new InvalidOperationException(
                "Multi-box feature failed: " + name);
        }
        feature.Name = name;
    }

    private static void CreateRingX(
        IModelDoc2 doc,
        double centerX,
        double sizeX,
        double outerY,
        double outerZ,
        double innerY,
        double innerZ,
        string name)
    {
        string plane = Math.Abs(centerX) < 1e-12
            ? "Right"
            : CreateOffsetPlane(
                doc, "Right", centerX, "PLANE_" + name + "_X").Name;
        SelectPlane(doc, plane);
        doc.SketchManager.InsertSketch(true);
        doc.SketchManager.AddToDB = true;
        try
        {
            AddSketchRectangle(
                doc, 0, 0, outerZ, outerY);
            AddSketchRectangle(
                doc, 0, 0, innerZ, innerY);
        }
        finally
        {
            doc.SketchManager.AddToDB = false;
        }
        doc.SketchManager.InsertSketch(true);
        RenameLatestProfile(doc, name + "_SKETCH");
        IFeature feature = doc.FeatureManager.FeatureExtrusion3(
            false, false, false, 0, 0,
            sizeX / 2.0, sizeX / 2.0,
            false, false, false, false,
            0, 0, false, false, false, false,
            true, true, true, 0, 0, false);
        if (feature == null)
        {
            throw new InvalidOperationException(
                "Ring feature failed: " + name);
        }
        feature.Name = name;
    }

    private static void AddSketchRectangle(
        IModelDoc2 doc,
        double centerU,
        double centerV,
        double sizeU,
        double sizeV)
    {
        double u0 = centerU - sizeU / 2.0;
        double u1 = centerU + sizeU / 2.0;
        double v0 = centerV - sizeV / 2.0;
        double v1 = centerV + sizeV / 2.0;
        doc.SketchManager.CreateLine(u0, v0, 0, u1, v0, 0);
        doc.SketchManager.CreateLine(u1, v0, 0, u1, v1, 0);
        doc.SketchManager.CreateLine(u1, v1, 0, u0, v1, 0);
        doc.SketchManager.CreateLine(u0, v1, 0, u0, v0, 0);
    }

    private static void CreateBoxZ(
        IModelDoc2 doc,
        double centerX,
        double centerY,
        double centerZ,
        double sizeX,
        double sizeY,
        double sizeZ,
        string name)
    {
        string plane = Math.Abs(centerZ) < 1e-12
            ? "Front"
            : CreateOffsetPlane(
                doc, "Front", centerZ, "PLANE_" + name + "_Z").Name;
        CreateCenteredBoxOnSelectedPlane(
            doc, plane, centerX, centerY,
            sizeX, sizeY, sizeZ / 2.0, name);
    }

    private static void CreateCenteredBoxOnSelectedPlane(
        IModelDoc2 doc,
        string plane,
        double centerU,
        double centerV,
        double sizeU,
        double sizeV,
        double halfDepth,
        string name)
    {
        SelectPlane(doc, plane);
        doc.SketchManager.InsertSketch(true);
        doc.SketchManager.AddToDB = true;
        try
        {
            double u0 = centerU - sizeU / 2.0;
            double u1 = centerU + sizeU / 2.0;
            double v0 = centerV - sizeV / 2.0;
            double v1 = centerV + sizeV / 2.0;
            doc.SketchManager.CreateLine(u0, v0, 0, u1, v0, 0);
            doc.SketchManager.CreateLine(u1, v0, 0, u1, v1, 0);
            doc.SketchManager.CreateLine(u1, v1, 0, u0, v1, 0);
            doc.SketchManager.CreateLine(u0, v1, 0, u0, v0, 0);
        }
        finally
        {
            doc.SketchManager.AddToDB = false;
        }
        doc.SketchManager.InsertSketch(true);
        RenameLatestProfile(doc, name + "_SKETCH");
        IFeature feature = doc.FeatureManager.FeatureExtrusion3(
            false, false, false, 0, 0,
            halfDepth, halfDepth,
            false, false, false, false,
            0, 0, false, false, false, false,
            true, true, true, 0, 0, false);
        if (feature == null)
        {
            throw new InvalidOperationException("Box feature failed: " + name);
        }
        feature.Name = name;
    }

    private static void CreateCylinderX(
        IModelDoc2 doc,
        double centerX,
        double centerY,
        double centerZ,
        double radius,
        double length,
        string name)
    {
        string plane = Math.Abs(centerX) < 1e-12
            ? "Right"
            : CreateOffsetPlane(
                doc, "Right", centerX, "PLANE_" + name + "_X").Name;
        SelectPlane(doc, plane);
        doc.SketchManager.InsertSketch(true);
        doc.SketchManager.CreateCircleByRadius(
            -centerZ, centerY, 0, radius);
        doc.SketchManager.InsertSketch(true);
        RenameLatestProfile(doc, name + "_SKETCH");
        IFeature feature = doc.FeatureManager.FeatureExtrusion3(
            false, false, false, 0, 0,
            length / 2.0, length / 2.0,
            false, false, false, false,
            0, 0, false, false, false, false,
            true, true, true, 0, 0, false);
        if (feature == null)
        {
            throw new InvalidOperationException(
                "Cylinder-X feature failed: " + name);
        }
        feature.Name = name;
    }

    private static void CreateCylinderZ(
        IModelDoc2 doc,
        double centerX,
        double centerY,
        double centerZ,
        double radius,
        double length,
        string name)
    {
        string plane = Math.Abs(centerZ) < 1e-12
            ? "Front"
            : CreateOffsetPlane(
                doc, "Front", centerZ, "PLANE_" + name + "_Z").Name;
        SelectPlane(doc, plane);
        doc.SketchManager.InsertSketch(true);
        doc.SketchManager.CreateCircleByRadius(
            centerX, centerY, 0, radius);
        doc.SketchManager.InsertSketch(true);
        RenameLatestProfile(doc, name + "_SKETCH");
        IFeature feature = doc.FeatureManager.FeatureExtrusion3(
            false, false, false, 0, 0,
            length / 2.0, length / 2.0,
            false, false, false, false,
            0, 0, false, false, false, false,
            true, true, true, 0, 0, false);
        if (feature == null)
        {
            throw new InvalidOperationException(
                "Cylinder-Z feature failed: " + name);
        }
        feature.Name = name;
    }

    private static IFeature CreateOffsetPlane(
        IModelDoc2 doc, string basePlane, double offset, string name)
    {
        SelectPlane(doc, basePlane);
        int constraint = 8;
        double distance = offset;
        if (offset < 0)
        {
            constraint = 8 | 256;
            distance = -offset;
        }
        IFeature feature = (IFeature)doc.FeatureManager.InsertRefPlane(
            constraint, distance, 0, 0, 0, 0);
        if (feature == null)
        {
            throw new InvalidOperationException(
                "Reference plane creation failed: " + name);
        }
        feature.Name = name;
        doc.ClearSelection2(true);
        return feature;
    }

    private static void SelectPlane(IModelDoc2 doc, string name)
    {
        doc.ClearSelection2(true);
        bool selected = doc.Extension.SelectByID2(
            name, "PLANE", 0, 0, 0, false, 0, null, 0);
        if (!selected)
        {
            throw new InvalidOperationException("Cannot select plane: " + name);
        }
    }

    private static void AddBoxWire(
        IModelDoc2 doc,
        double xmin,
        double xmax,
        double ymin,
        double ymax,
        double zmin,
        double zmax)
    {
        double[][] p =
        {
            new[] { xmin, ymin, zmin }, new[] { xmin, ymax, zmin },
            new[] { xmin, ymax, zmax }, new[] { xmin, ymin, zmax },
            new[] { xmax, ymin, zmin }, new[] { xmax, ymax, zmin },
            new[] { xmax, ymax, zmax }, new[] { xmax, ymin, zmax }
        };
        int[,] edges =
        {
            { 0, 1 }, { 1, 2 }, { 2, 3 }, { 3, 0 },
            { 4, 5 }, { 5, 6 }, { 6, 7 }, { 7, 4 },
            { 0, 4 }, { 1, 5 }, { 2, 6 }, { 3, 7 }
        };
        for (int i = 0; i < edges.GetLength(0); i++)
        {
            double[] a = p[edges[i, 0]];
            double[] b = p[edges[i, 1]];
            doc.SketchManager.CreateLine(
                a[0], a[1], a[2], b[0], b[1], b[2]);
        }
    }

    private static void AddRectangleWireAtX(
        IModelDoc2 doc,
        double x,
        double ymin,
        double ymax,
        double zmin,
        double zmax)
    {
        doc.SketchManager.CreateLine(x, ymin, zmin, x, ymax, zmin);
        doc.SketchManager.CreateLine(x, ymax, zmin, x, ymax, zmax);
        doc.SketchManager.CreateLine(x, ymax, zmax, x, ymin, zmax);
        doc.SketchManager.CreateLine(x, ymin, zmax, x, ymin, zmin);
    }

    private static void RenameLatestProfile(IModelDoc2 doc, string name)
    {
        IFeature latest = null;
        for (IFeature feature = (IFeature)doc.FirstFeature();
             feature != null;
             feature = (IFeature)feature.GetNextFeature())
        {
            string type = feature.GetTypeName2();
            if (type != null &&
                type.IndexOf(
                    "ProfileFeature", StringComparison.OrdinalIgnoreCase) >= 0)
            {
                latest = feature;
            }
        }
        if (latest != null)
        {
            latest.Name = name;
        }
    }

    private static IModelDoc2 NewPart()
    {
        IModelDoc2 doc = (IModelDoc2)sw.NewDocument(
            partTemplate, 0, 0, 0);
        if (doc == null)
        {
            throw new InvalidOperationException("Cannot create part document");
        }
        return doc;
    }

    private static IModelDoc2 NewAssembly()
    {
        IModelDoc2 doc = (IModelDoc2)sw.NewDocument(
            assemblyTemplate, 0, 0, 0);
        if (doc == null)
        {
            throw new InvalidOperationException("Cannot create assembly document");
        }
        return doc;
    }

    private static void SaveDocument(IModelDoc2 doc, string path)
    {
        Directory.CreateDirectory(Path.GetDirectoryName(path));
        int errors = 0;
        int warnings = 0;
        bool saved = doc.Extension.SaveAs(path, 0, 1, null, ref errors, ref warnings);
        if (!saved || errors != 0)
        {
            throw new InvalidOperationException(
                "Save failed: " + path +
                " errors=" + errors + " warnings=" + warnings);
        }
        if (!generatedFiles.Contains(path, StringComparer.OrdinalIgnoreCase))
        {
            generatedFiles.Add(path);
        }
    }

    private static void SaveAndClose(IModelDoc2 doc, string path)
    {
        doc.EditRebuild3();
        SaveDocument(doc, path);
        string title = doc.GetTitle();
        sw.CloseDoc(title);
    }

    private static IComponent2 AddAssemblyComponent(
        IAssemblyDoc assembly, string path, Transform3 transform)
    {
        RequireFile(path);
        int documentType = path.EndsWith(
            ".SLDASM", StringComparison.OrdinalIgnoreCase) ? 2 : 1;
        int loadErrors = 0;
        int loadWarnings = 0;
        IModelDoc2 loaded = sw.OpenDoc6(
            path, documentType, 1, "",
            ref loadErrors, ref loadWarnings);
        if (loaded == null || loadErrors != 0)
        {
            throw new InvalidOperationException(
                "Cannot preload assembly component: " + path +
                " errors=" + loadErrors + " warnings=" + loadWarnings);
        }
        IModelDoc2 assemblyDoc = (IModelDoc2)assembly;
        int activationErrors = 0;
        object activated = sw.ActivateDoc3(
            assemblyDoc.GetTitle(), true, 0, ref activationErrors);
        if (activated == null || activationErrors != 0)
        {
            throw new InvalidOperationException(
                "Cannot reactivate destination assembly: " +
                assemblyDoc.GetTitle() + " errors=" + activationErrors);
        }
        IComponent2 component = assembly.AddComponent5(
            path, 0, "", false, "",
            transform.T[0], transform.T[1], transform.T[2]);
        if (component == null)
        {
            throw new InvalidOperationException(
                "Cannot add assembly component: " + path);
        }
        component.Transform2 = CreateMathTransform(transform);
        component.Select4(false, null, false);
        assembly.FixComponent();
        component.DeSelect();
        return component;
    }

    private static MathTransform CreateMathTransform(Transform3 transform)
    {
        IMathUtility utility = (IMathUtility)sw.GetMathUtility();
        double[] data = new double[16];
        data[0] = transform.R[0, 0];
        data[1] = transform.R[1, 0];
        data[2] = transform.R[2, 0];
        data[3] = transform.R[0, 1];
        data[4] = transform.R[1, 1];
        data[5] = transform.R[2, 1];
        data[6] = transform.R[0, 2];
        data[7] = transform.R[1, 2];
        data[8] = transform.R[2, 2];
        data[9] = transform.T[0];
        data[10] = transform.T[1];
        data[11] = transform.T[2];
        data[12] = 1;
        data[13] = 0;
        data[14] = 0;
        data[15] = 0;
        return (MathTransform)utility.CreateTransform(data);
    }

    private static Transform3 TSm()
    {
        return new Transform3(
            new double[,]
            {
                { 0, 0, 1 },
                { 0, 1, 0 },
                { -1, 0, 0 }
            },
            new[] { MountX, 0.0, 0.0 });
    }

    private static Transform3 GetEVirtualTransform(UrdfData urdf)
    {
        JointRecord gripperJoint =
            urdf.Joints.First(x => x.Name == "gripper_joint");
        Transform3 translationOnly = new Transform3(
            new double[,]
            {
                { 1, 0, 0 },
                { 0, 1, 0 },
                { 0, 0, 1 }
            },
            gripperJoint.Xyz);
        return Transform3.Multiply(
            urdf.Transforms[gripperJoint.Parent], translationOnly);
    }

    private static UrdfData ParseUrdf(string path)
    {
        XmlDocument xml = new XmlDocument();
        xml.Load(path);
        UrdfData data = new UrdfData(path);
        data.Transforms["base_link"] = Transform3.Identity();
        foreach (XmlNode jointNode in xml.SelectNodes("/robot/joint"))
        {
            string name = jointNode.Attributes["name"].Value;
            string type = jointNode.Attributes["type"].Value;
            string parent =
                jointNode.SelectSingleNode("parent").Attributes["link"].Value;
            string child =
                jointNode.SelectSingleNode("child").Attributes["link"].Value;
            XmlNode origin = jointNode.SelectSingleNode("origin");
            double[] xyz = ParseTriple(origin.Attributes["xyz"].Value);
            double[] rpy = ParseTriple(origin.Attributes["rpy"].Value);
            XmlNode axisNode = jointNode.SelectSingleNode("axis");
            double[] axis = axisNode == null
                ? new[] { 0.0, 0.0, 0.0 }
                : ParseTriple(axisNode.Attributes["xyz"].Value);
            JointRecord joint = new JointRecord(
                name, type, parent, child, xyz, rpy, axis);
            data.Joints.Add(joint);
            if (!data.Transforms.ContainsKey(parent))
            {
                throw new InvalidOperationException(
                    "URDF parent transform unresolved: " + parent);
            }
            data.Transforms[child] = Transform3.Multiply(
                data.Transforms[parent], Transform3.FromXyzRpy(xyz, rpy));
        }
        if (data.Transforms.Count != 10 || data.Joints.Count != 9)
        {
            throw new InvalidOperationException(
                "B601 topology mismatch: links=" + data.Transforms.Count +
                " joints=" + data.Joints.Count);
        }
        return data;
    }

    private static double[] ParseTriple(string text)
    {
        return text.Split(
                new[] { ' ' }, StringSplitOptions.RemoveEmptyEntries)
            .Select(x => double.Parse(x, CultureInfo.InvariantCulture))
            .ToArray();
    }

    private static StlBounds ReadBinaryStlBounds(string path)
    {
        using (FileStream stream = File.OpenRead(path))
        using (BinaryReader reader = new BinaryReader(stream))
        {
            reader.ReadBytes(80);
            uint triangles = reader.ReadUInt32();
            double[] min =
            {
                double.PositiveInfinity,
                double.PositiveInfinity,
                double.PositiveInfinity
            };
            double[] max =
            {
                double.NegativeInfinity,
                double.NegativeInfinity,
                double.NegativeInfinity
            };
            for (uint i = 0; i < triangles; i++)
            {
                reader.ReadSingle();
                reader.ReadSingle();
                reader.ReadSingle();
                for (int vertex = 0; vertex < 3; vertex++)
                {
                    for (int axis = 0; axis < 3; axis++)
                    {
                        double value = reader.ReadSingle();
                        if (value < min[axis]) min[axis] = value;
                        if (value > max[axis]) max[axis] = value;
                    }
                }
                reader.ReadUInt16();
            }
            return new StlBounds(triangles, min, max);
        }
    }

    private static string Sha256(string path)
    {
        using (SHA256 sha = SHA256.Create())
        using (FileStream stream = File.OpenRead(path))
        {
            return BitConverter.ToString(sha.ComputeHash(stream))
                .Replace("-", "").ToLowerInvariant();
        }
    }

    private static string RelativeToCadRoot(string path)
    {
        Uri rootUri = new Uri(cadRoot.TrimEnd('\\') + "\\");
        Uri pathUri = new Uri(path);
        return Uri.UnescapeDataString(
            rootUri.MakeRelativeUri(pathUri).ToString()).Replace('/', '\\');
    }

    private static string Format(double[] values)
    {
        return string.Join(
            ",", values.Select(
                x => x.ToString("R", CultureInfo.InvariantCulture)).ToArray());
    }

    private static string Csv(string value)
    {
        return "\"" + (value ?? "").Replace("\"", "\"\"") + "\"";
    }

    private static void RequireFile(string path)
    {
        if (!File.Exists(path))
        {
            throw new FileNotFoundException("Required file missing", path);
        }
    }

    private sealed class ViewRecord
    {
        public readonly string Id;
        public readonly string File;
        public readonly string Caption;
        public ViewRecord(string id, string file, string caption)
        {
            Id = id;
            File = file;
            Caption = caption;
        }
    }

    private sealed class BoxCrossSection
    {
        public readonly double CenterY;
        public readonly double CenterZ;
        public readonly double SizeY;
        public readonly double SizeZ;
        public BoxCrossSection(
            double centerY, double centerZ, double sizeY, double sizeZ)
        {
            CenterY = centerY;
            CenterZ = centerZ;
            SizeY = sizeY;
            SizeZ = sizeZ;
        }
    }

    private sealed class StlBounds
    {
        public readonly uint Triangles;
        public readonly double[] Min;
        public readonly double[] Max;
        public StlBounds(uint triangles, double[] min, double[] max)
        {
            Triangles = triangles;
            Min = min;
            Max = max;
        }
    }

    private sealed class JointRecord
    {
        public readonly string Name;
        public readonly string Type;
        public readonly string Parent;
        public readonly string Child;
        public readonly double[] Xyz;
        public readonly double[] Rpy;
        public readonly double[] Axis;
        public JointRecord(
            string name, string type, string parent, string child,
            double[] xyz, double[] rpy, double[] axis)
        {
            Name = name;
            Type = type;
            Parent = parent;
            Child = child;
            Xyz = xyz;
            Rpy = rpy;
            Axis = axis;
        }
    }

    private sealed class UrdfData
    {
        public readonly string Path;
        public readonly List<JointRecord> Joints =
            new List<JointRecord>();
        public readonly Dictionary<string, Transform3> Transforms =
            new Dictionary<string, Transform3>();
        public UrdfData(string path)
        {
            Path = path;
        }
    }

    private sealed class Transform3
    {
        public readonly double[,] R;
        public readonly double[] T;
        public Transform3(double[,] rotation, double[] translation)
        {
            R = rotation;
            T = translation;
        }

        public static Transform3 Identity()
        {
            return new Transform3(
                new double[,]
                {
                    { 1, 0, 0 },
                    { 0, 1, 0 },
                    { 0, 0, 1 }
                },
                new[] { 0.0, 0.0, 0.0 });
        }

        public static Transform3 Translate(double x, double y, double z)
        {
            return new Transform3(
                new double[,]
                {
                    { 1, 0, 0 },
                    { 0, 1, 0 },
                    { 0, 0, 1 }
                },
                new[] { x, y, z });
        }

        public static Transform3 RotationX(double angle)
        {
            double c = Math.Cos(angle);
            double s = Math.Sin(angle);
            return new Transform3(
                new double[,]
                {
                    { 1, 0, 0 },
                    { 0, c, -s },
                    { 0, s, c }
                },
                new[] { 0.0, 0.0, 0.0 });
        }

        public static Transform3 FromXyzRpy(double[] xyz, double[] rpy)
        {
            double cr = Math.Cos(rpy[0]);
            double sr = Math.Sin(rpy[0]);
            double cp = Math.Cos(rpy[1]);
            double sp = Math.Sin(rpy[1]);
            double cy = Math.Cos(rpy[2]);
            double sy = Math.Sin(rpy[2]);
            double[,] rotation =
            {
                { cy * cp, cy * sp * sr - sy * cr,
                           cy * sp * cr + sy * sr },
                { sy * cp, sy * sp * sr + cy * cr,
                           sy * sp * cr - cy * sr },
                { -sp, cp * sr, cp * cr }
            };
            return new Transform3(rotation, xyz);
        }

        public static Transform3 Multiply(Transform3 a, Transform3 b)
        {
            double[,] rotation = new double[3, 3];
            double[] translation = new double[3];
            for (int i = 0; i < 3; i++)
            {
                for (int j = 0; j < 3; j++)
                {
                    for (int k = 0; k < 3; k++)
                    {
                        rotation[i, j] += a.R[i, k] * b.R[k, j];
                    }
                }
                translation[i] = a.T[i];
                for (int k = 0; k < 3; k++)
                {
                    translation[i] += a.R[i, k] * b.T[k];
                }
            }
            return new Transform3(rotation, translation);
        }

        public double[] Rotate(double[] vector)
        {
            double[] result = new double[3];
            for (int i = 0; i < 3; i++)
            {
                for (int k = 0; k < 3; k++)
                {
                    result[i] += R[i, k] * vector[k];
                }
            }
            return result;
        }
    }
}
