using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using SolidWorks.Interop.sldworks;

public static class SerGeometryOnlyInspector
{
    private static ISldWorks sw;

    public static string Run(string projectRoot)
    {
        CultureInfo.CurrentCulture = CultureInfo.InvariantCulture;
        CultureInfo.CurrentUICulture = CultureInfo.InvariantCulture;
        sw = (ISldWorks)Activator.CreateInstance(
            Type.GetTypeFromProgID("SldWorks.Application"));
        sw.Visible = true;

        string cadRoot = Path.Combine(
            projectRoot,
            "20_engineering",
            "cad",
            "Space_Embodied_Robot_CAD_V0_1");
        var output = new List<string>();
        output.Add("INSPECTOR|SER_GEOMETRY_ONLY_V0_1");
        output.Add("SOLIDWORKS_VERSION|" + sw.RevisionNumber());

        InspectPart(
            Path.Combine(cadRoot, "00_Master_Skeleton", "SER_Master_Skeleton.SLDPRT"),
            new[] { "CS_S", "CS_M", "CS_A0", "MASTER_ENVELOPE_AND_FRAME_WIRES" },
            new string[0],
            output);

        InspectPart(
            Path.Combine(cadRoot, "01_Service_Bus", "01_Service_Bus.SLDPRT"),
            new[]
            {
                "BUS_ENVELOPE",
                "ADAPTER_RECESS_160",
                "SERVICER_FLANGE_RING_160",
                "CS_S",
                "CS_M"
            },
            new[]
            {
                "BUS_WIDTH@BUS_ENVELOPE_SKETCH",
                "BUS_HEIGHT@BUS_ENVELOPE_SKETCH",
                "BUS_HALF_LENGTH_POS@BUS_ENVELOPE",
                "BUS_HALF_LENGTH_NEG@BUS_ENVELOPE",
                "ADAPTER_RECESS_Y@ADAPTER_RECESS_160_SKETCH",
                "ADAPTER_RECESS_Z@ADAPTER_RECESS_160_SKETCH",
                "ADAPTER_RECESS_DEPTH@ADAPTER_RECESS_160",
                "SERVICER_FLANGE_Y@SERVICER_FLANGE_RING_SKETCH",
                "SERVICER_FLANGE_Z@SERVICER_FLANGE_RING_SKETCH",
                "FLANGE_CENTER_CLEARANCE_DIAMETER@SERVICER_FLANGE_RING_SKETCH",
                "SERVICER_FLANGE_DEPTH@SERVICER_FLANGE_RING_160"
            },
            output);

        InspectPart(
            Path.Combine(cadRoot, "02_Robot_Mount", "02_B601_Mount_Adapter.SLDPRT"),
            new[]
            {
                "ADAPTER_BOSS_D100",
                "ADAPTER_PLATE_160",
                "B601_BOLT_PATTERN_PCD80_PLACEHOLDER",
                "CABLE_PASSAGE_KEEP_OUT_20x40",
                "CS_M_A0"
            },
            new[]
            {
                "ADAPTER_BOSS_DIAMETER@ADAPTER_BOSS_SKETCH",
                "ADAPTER_BOSS_HEIGHT@ADAPTER_BOSS_D100",
                "ADAPTER_PLATE_X@ADAPTER_PLATE_SKETCH",
                "ADAPTER_PLATE_Y@ADAPTER_PLATE_SKETCH",
                "ADAPTER_PLATE_THICKNESS@ADAPTER_PLATE_160"
            },
            output);

        foreach (string link in new[]
        {
            "base_link",
            "link1",
            "link2",
            "link3",
            "link4",
            "link5",
            "link6",
            "gripper_link",
            "gripper_left",
            "gripper_right"
        })
        {
            InspectPart(
                Path.Combine(
                    cadRoot,
                    "03_B601_Interface",
                    "links",
                    link + "_bbox_ref.SLDPRT"),
                new[] { "BBOX_PROXY_" + link },
                new[]
                {
                    "BBOX_Z@BBOX_SKETCH_" + link,
                    "BBOX_Y@BBOX_SKETCH_" + link,
                    "BBOX_HALF_X_POS@BBOX_PROXY_" + link,
                    "BBOX_HALF_X_NEG@BBOX_PROXY_" + link
                },
                output);
        }

        InspectAssembly(
            Path.Combine(
                cadRoot,
                "03_B601_Interface",
                "B601_Reference_Assembly.SLDASM"),
            "B601_REFERENCE",
            output);
        InspectAssembly(
            Path.Combine(cadRoot, "Assembly", "12U_Master_Skeleton.SLDASM"),
            "TOP_ASSEMBLY",
            output);

        string result = string.Join(System.Environment.NewLine, output) +
                        System.Environment.NewLine;
        string evidenceDir = Path.Combine(cadRoot, "evidence");
        Directory.CreateDirectory(evidenceDir);
        File.WriteAllText(
            Path.Combine(evidenceDir, "native_inspection.log"),
            result,
            new System.Text.UTF8Encoding(false));
        return result;
    }

    private static void InspectPart(
        string path,
        IEnumerable<string> expectedFeatures,
        IEnumerable<string> expectedDimensions,
        IList<string> output)
    {
        IModelDoc2 doc = Open(path, 1);
        IPartDoc part = (IPartDoc)doc;
        double[] partBox = (double[])part.GetPartBox(true);
        output.Add("DOC|PART|" + path + "|OPEN_PASS");
        output.Add("PART_BBOX_M|" + Path.GetFileName(path) + "|" +
                   Format(partBox));
        object solidBodies = part.GetBodies2(0, true);
        int solidBodyCount = solidBodies is object[]
            ? ((object[])solidBodies).Length
            : 0;
        output.Add("PART_SOLID_BODY_COUNT|" + Path.GetFileName(path) + "|" +
                   solidBodyCount.ToString(CultureInfo.InvariantCulture));
        InspectCommonProperties(doc, path, output);

        if (Path.GetFileNameWithoutExtension(path).EndsWith(
                "_bbox_ref",
                StringComparison.OrdinalIgnoreCase))
        {
            CustomPropertyManager properties =
                doc.Extension.CustomPropertyManager[""];
            string minRaw;
            string minResolved;
            string maxRaw;
            string maxResolved;
            bool hasMin = properties.Get4(
                "BBOX_MIN_M", false, out minRaw, out minResolved);
            bool hasMax = properties.Get4(
                "BBOX_MAX_M", false, out maxRaw, out maxResolved);
            double[] expectedBox = hasMin && hasMax
                ? ParseBox(minRaw, maxRaw)
                : null;
            double error = MaxAbsDifference(partBox, expectedBox);
            output.Add("BBOX_SOURCE_AXIS_MATCH|" + Path.GetFileName(path) + "|" +
                       (error < 1e-8 ? "PASS" : "FAIL") + "|" +
                       error.ToString("R", CultureInfo.InvariantCulture));
        }

        var featureNames = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        for (IFeature feature = (IFeature)doc.FirstFeature();
             feature != null;
             feature = (IFeature)feature.GetNextFeature())
        {
            featureNames.Add(feature.Name);
            output.Add("FEATURE|" + Path.GetFileName(path) + "|" +
                       feature.Name + "|" + feature.GetTypeName2());
        }
        foreach (string name in expectedFeatures)
        {
            output.Add("EXPECTED_FEATURE|" + Path.GetFileName(path) + "|" +
                       name + "|" + (featureNames.Contains(name) ? "PASS" : "FAIL"));
        }

        foreach (string name in expectedDimensions)
        {
            IDimension dimension = (IDimension)doc.Parameter(name);
            if (dimension == null)
            {
                output.Add("NAMED_DIMENSION|" + Path.GetFileName(path) + "|" +
                           name + "|FAIL_NOT_FOUND");
                continue;
            }
            object values = dimension.GetSystemValue3(1, null);
            output.Add("NAMED_DIMENSION|" + Path.GetFileName(path) + "|" +
                       name + "|PASS|" + FormatValue(values));
        }
    }

    private static void InspectAssembly(
        string path,
        string label,
        IList<string> output)
    {
        IModelDoc2 doc = Open(path, 2);
        IAssemblyDoc assembly = (IAssemblyDoc)doc;
        output.Add("DOC|ASSEMBLY|" + path + "|OPEN_PASS");
        InspectCommonProperties(doc, path, output);
        output.Add("ASSEMBLY_COMPONENT_COUNT|" + label + "|" +
                   assembly.GetComponentCount(true).ToString(CultureInfo.InvariantCulture));
        output.Add("ASSEMBLY_BBOX_M|" + label + "|" +
                   Format((double[])assembly.GetBox(0)));

        object componentObject = assembly.GetComponents(true);
        if (componentObject is object[])
        {
            foreach (object item in (object[])componentObject)
            {
                IComponent2 component = (IComponent2)item;
                MathTransform transform = component.Transform2;
                double[] transformData = transform == null
                    ? null
                    : (double[])transform.ArrayData;
                output.Add("COMPONENT|" + label + "|" + component.Name2 + "|" +
                           component.GetPathName() + "|" +
                           (transformData == null
                               ? "NULL_TRANSFORM"
                               : Format(transformData)) + "|" +
                           (component.IsFixed() ? "FIXED" : "FLOATING"));

                if (label == "TOP_ASSEMBLY" &&
                    (component.Name2.StartsWith(
                         "02_B601_Mount_Adapter",
                         StringComparison.OrdinalIgnoreCase) ||
                     component.Name2.StartsWith(
                         "B601_Reference_Assembly",
                         StringComparison.OrdinalIgnoreCase)))
                {
                    double[] expected =
                    {
                        0, 0, -1,
                        0, 1, 0,
                        1, 0, 0,
                        0.18525, 0, 0,
                        1, 0, 0, 0
                    };
                    output.Add("TOP_T_SM_CONTRACT|" + component.Name2 + "|" +
                               (MaxAbsDifference(transformData, expected) < 1e-10
                                   ? "PASS"
                                   : "FAIL"));
                }
            }
        }

        object allComponentObject = assembly.GetComponents(false);
        var componentBoxes = new Dictionary<string, double[]>(
            StringComparer.OrdinalIgnoreCase);
        if (allComponentObject is object[])
        {
            foreach (object item in (object[])allComponentObject)
            {
                IComponent2 component = (IComponent2)item;
                MathTransform totalTransform = component.GetTotalTransform(true);
                object boxObject = component.GetBox(false, false);
                double[] componentBox = boxObject as double[];
                componentBoxes[component.Name2] = componentBox;
                output.Add("COMPONENT_BOX|" + label + "|" + component.Name2 + "|" +
                           Format(componentBox) + "|" +
                           (totalTransform == null
                               ? "NULL_TOTAL_TRANSFORM"
                               : Format((double[])totalTransform.ArrayData)));
            }
        }

        if (label == "TOP_ASSEMBLY")
        {
            double[] busBox = FindBox(componentBoxes, "01_Service_Bus-1");
            double[] adapterBox = FindBox(
                componentBoxes, "02_B601_Mount_Adapter-1");
            double[] baseBox = FindBox(
                componentBoxes,
                "B601_Reference_Assembly-1/base_link_bbox_ref-1");
            bool stackPass =
                busBox != null &&
                adapterBox != null &&
                baseBox != null &&
                Math.Abs(busBox[3] - 0.18525) < 1e-8 &&
                Math.Abs(adapterBox[0] - 0.15825) < 1e-8 &&
                Math.Abs(adapterBox[3] - 0.18525) < 1e-8 &&
                baseBox[0] >= 0.18525 - 1e-8;
            output.Add("EMBEDDED_STACKUP_X|" +
                       (stackPass ? "PASS" : "FAIL") + "|" +
                       "BUS_MAX=" + ValueAt(busBox, 3) + "|" +
                       "ADAPTER_MIN=" + ValueAt(adapterBox, 0) + "|" +
                       "ADAPTER_MAX=" + ValueAt(adapterBox, 3) + "|" +
                       "BASE_MIN=" + ValueAt(baseBox, 0));
        }
    }

    private static void InspectCommonProperties(
        IModelDoc2 doc,
        string path,
        IList<string> output)
    {
        CustomPropertyManager properties =
            doc.Extension.CustomPropertyManager[""];
        foreach (string property in new[]
        {
            "STATUS",
            "PROFILE",
            "CLAIM_LIMIT",
            "NO_DYNAMICS_USE",
            "TARGET_INCLUDED",
            "ROLE",
            "REPRESENTATION"
        })
        {
            string raw;
            string resolved;
            bool exists = properties.Get4(property, false, out raw, out resolved);
            output.Add("PROPERTY|" + Path.GetFileName(path) + "|" + property + "|" +
                       (exists ? "PASS" : "FAIL") + "|" + raw + "|" + resolved);
        }
    }

    private static IModelDoc2 Open(string path, int documentType)
    {
        if (!File.Exists(path))
        {
            throw new FileNotFoundException("Expected SolidWorks file missing", path);
        }
        int errors = 0;
        int warnings = 0;
        IModelDoc2 doc = sw.OpenDoc6(path, documentType, 1, "", ref errors, ref warnings);
        if (doc == null || errors != 0)
        {
            throw new InvalidOperationException(
                "SolidWorks open failed: " + path +
                " errors=" + errors.ToString(CultureInfo.InvariantCulture) +
                " warnings=" + warnings.ToString(CultureInfo.InvariantCulture));
        }
        return doc;
    }

    private static string Format(double[] values)
    {
        if (values == null) return "NULL";
        return string.Join(",", values.Select(
            x => x.ToString("R", CultureInfo.InvariantCulture)).ToArray());
    }

    private static string FormatValue(object value)
    {
        if (value == null) return "NULL";
        if (value is double[]) return Format((double[])value);
        if (value is object[])
        {
            return string.Join(",", ((object[])value).Select(
                x => Convert.ToString(x, CultureInfo.InvariantCulture)).ToArray());
        }
        return Convert.ToString(value, CultureInfo.InvariantCulture);
    }

    private static double MaxAbsDifference(double[] actual, double[] expected)
    {
        if (actual == null || expected == null || actual.Length != expected.Length)
        {
            return double.PositiveInfinity;
        }
        double maximum = 0;
        for (int i = 0; i < actual.Length; i++)
        {
            maximum = Math.Max(maximum, Math.Abs(actual[i] - expected[i]));
        }
        return maximum;
    }

    private static double[] ParseBox(string minimum, string maximum)
    {
        double[] min = minimum.Split(',').Select(
            x => double.Parse(x, CultureInfo.InvariantCulture)).ToArray();
        double[] max = maximum.Split(',').Select(
            x => double.Parse(x, CultureInfo.InvariantCulture)).ToArray();
        if (min.Length != 3 || max.Length != 3)
        {
            return null;
        }
        return new[] { min[0], min[1], min[2], max[0], max[1], max[2] };
    }

    private static double[] FindBox(
        IDictionary<string, double[]> boxes,
        string name)
    {
        double[] value;
        return boxes.TryGetValue(name, out value) ? value : null;
    }

    private static string ValueAt(double[] values, int index)
    {
        return values == null
            ? "NULL"
            : values[index].ToString("R", CultureInfo.InvariantCulture);
    }
}
