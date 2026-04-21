import xml.etree.ElementTree as ET
import xml.dom.minidom
from models import BPMNProcess

"""
  The AI only provides the logic (JSON). This module takes that data and generates a
  valid BPMN 2.0 XML file.
   * It calculates coordinates (X/Y), draws arrows (Sequence Flows), and creates
     "Swimlanes" for different roles.
   * The resulting file can be opened in professional tools like Camunda or Cawemo.
"""


def generate_bpmn_xml(process: BPMNProcess) -> str:
    """
    Generates a valid BPMN 2.0 XML string from a BPMNProcess model, 
    implementing an auto-layout grid and orthogonal routing.
    """
    # Layout Constants
    BOX_WIDTH = 100
    BOX_HEIGHT = 80
    GRID_X_SPACING = 180
    LANE_HEIGHT = 200
    LANE_START_Y = 50

    # Define Namespaces
    bpmn_ns = "http://www.omg.org/spec/BPMN/20100524/MODEL"
    bpmndi_ns = "http://www.omg.org/spec/BPMN/20100524/DI"
    dc_ns = "http://www.omg.org/spec/DD/20100524/DC"
    di_ns = "http://www.omg.org/spec/DD/20100524/DI"

    ET.register_namespace("bpmn", bpmn_ns)
    ET.register_namespace("bpmndi", bpmndi_ns)
    ET.register_namespace("dc", dc_ns)
    ET.register_namespace("di", di_ns)

    # Create Root Element
    root = ET.Element(
        f"{{{bpmn_ns}}}definitions",
        {
            "targetNamespace": "http://bpmn.io/schema/bpmn",
        },
    )

    # 1. Create Collaboration Element
    collaboration_id = "Collaboration_1"
    collaboration_elem = ET.SubElement(root, f"{{{bpmn_ns}}}collaboration", {"id": collaboration_id})
    
    participant_id = "Participant_1"
    ET.SubElement(
        collaboration_elem,
        f"{{{bpmn_ns}}}participant",
        {"id": participant_id, "name": process.process_name, "processRef": process.process_id}
    )

    # 2. Create Process Element
    process_id = process.process_id
    process_elem = ET.SubElement(
        root,
        f"{{{bpmn_ns}}}process",
        {"id": process_id, "name": process.process_name, "isExecutable": "true"},
    )

    # Add LaneSet
    if process.lanes:
        lane_set_elem = ET.SubElement(process_elem, f"{{{bpmn_ns}}}laneSet", {"id": "LaneSet_1"})
        for lane in process.lanes:
            lane_elem = ET.SubElement(lane_set_elem, f"{{{bpmn_ns}}}lane", {"id": lane.lane_id, "name": lane.name})
            # Add flowNodeRef for steps in this lane
            for step in process.steps:
                if step.lane_id == lane.lane_id:
                    node_ref = ET.SubElement(lane_elem, f"{{{bpmn_ns}}}flowNodeRef")
                    node_ref.text = step.step_id

    # Mapping model types to BPMN XML tags
    type_map = {
        "UserTask": "userTask",
        "ServiceTask": "serviceTask",
        "Gateway": "exclusiveGateway",
        "StartEvent": "startEvent",
        "EndEvent": "endEvent",
    }

    # Add Steps (Nodes)
    for step in process.steps:
        tag = type_map.get(step.type, "task")
        ET.SubElement(
            process_elem, f"{{{bpmn_ns}}}{tag}", {"id": step.step_id, "name": step.name}
        )

    # Add Sequence Flows
    for i, flow in enumerate(process.flows):
        flow_id = f"Flow_{i}"
        flow_attrib = {
            "id": flow_id,
            "sourceRef": flow.source_ref,
            "targetRef": flow.target_ref,
        }
        if flow.flow_name:
            flow_attrib["name"] = flow.flow_name

        flow_elem = ET.SubElement(
            process_elem, f"{{{bpmn_ns}}}sequenceFlow", flow_attrib
        )

        if flow.condition:
            cond_elem = ET.SubElement(flow_elem, f"{{{bpmn_ns}}}conditionExpression")
            cond_elem.text = flow.condition

    # --- Add BPMNDI Section ---
    diagram_elem = ET.SubElement(
        root, f"{{{bpmndi_ns}}}BPMNDiagram", {"id": "BPMNDiagram_1"}
    )
    plane_elem = ET.SubElement(
        diagram_elem,
        f"{{{bpmndi_ns}}}BPMNPlane",
        {"id": "BPMNPlane_1", "bpmnElement": collaboration_id},
    )

    # Helper for Lane Index
    lane_map = {lane.lane_id: i for i, lane in enumerate(process.lanes)}
    
    # Pre-calculate positions and sizes
    step_positions = {}
    for step in process.steps:
        lane_index = lane_map.get(step.lane_id, 0)
        
        # Dynamic Size Calculation
        if step.type in ["StartEvent", "EndEvent"]:
            width, height = 36, 36
        elif step.type == "Gateway":
            width, height = 50, 50
        else: # Tasks
            width, height = 100, 80
            
        x_center = step.grid_x * 200 + 250
        y_center = LANE_START_Y + (lane_index * LANE_HEIGHT) + (LANE_HEIGHT / 2)
        
        step_positions[step.step_id] = {
            "x_center": x_center,
            "y_center": y_center,
            "grid_x": step.grid_x,
            "lane_index": lane_index,
            "width": width,
            "height": height
        }

    # Add Participant Shape
    max_grid_x = max([s.grid_x for s in process.steps]) if process.steps else 5
    total_width = (max_grid_x + 1) * 200 + 200
    lane_count = len(process.lanes) if process.lanes else 1
    total_height = lane_count * LANE_HEIGHT
    
    participant_shape_id = f"{participant_id}_di"
    participant_shape_elem = ET.SubElement(
        plane_elem,
        f"{{{bpmndi_ns}}}BPMNShape",
        {"id": participant_shape_id, "bpmnElement": participant_id, "isHorizontal": "true"},
    )
    ET.SubElement(
        participant_shape_elem,
        f"{{{dc_ns}}}Bounds",
        {"x": "100", "y": str(LANE_START_Y), "width": str(total_width), "height": str(total_height)},
    )

    # Add Lane Shapes
    if process.lanes:
        for i, lane in enumerate(process.lanes):
            lane_shape_id = f"{lane.lane_id}_di"
            lane_shape_elem = ET.SubElement(
                plane_elem,
                f"{{{bpmndi_ns}}}BPMNShape",
                {"id": lane_shape_id, "bpmnElement": lane.lane_id, "isHorizontal": "true"},
            )
            ET.SubElement(
                lane_shape_elem,
                f"{{{dc_ns}}}Bounds",
                {"x": "130", "y": str(LANE_START_Y + i * LANE_HEIGHT), "width": str(total_width - 30), "height": str(LANE_HEIGHT)},
            )

    # Add Step Shapes
    for step in process.steps:
        pos = step_positions[step.step_id]
        shape_id = f"{step.step_id}_di"
        shape_elem = ET.SubElement(
            plane_elem,
            f"{{{bpmndi_ns}}}BPMNShape",
            {"id": shape_id, "bpmnElement": step.step_id},
        )

        width, height = pos["width"], pos["height"]
        ET.SubElement(
            shape_elem,
            f"{{{dc_ns}}}Bounds",
            {
                "x": str(pos["x_center"] - width/2),
                "y": str(pos["y_center"] - height/2),
                "width": str(width),
                "height": str(height),
            },
        )

        # Add Label for Shape
        label_elem = ET.SubElement(shape_elem, f"{{{bpmndi_ns}}}BPMNLabel")
        label_x = pos["x_center"] - 40
        label_y = pos["y_center"] + (height / 2) + 10
        ET.SubElement(
            label_elem,
            f"{{{dc_ns}}}Bounds",
            {"x": str(label_x), "y": str(label_y), "width": "80", "height": "20"},
        )

    # Add Edges with Auto-Routing
    for i, flow in enumerate(process.flows):
        flow_id = f"Flow_{i}"
        edge_id = f"{flow_id}_di"
        edge_elem = ET.SubElement(
            plane_elem,
            f"{{{bpmndi_ns}}}BPMNEdge",
            {"id": edge_id, "bpmnElement": flow_id},
        )

        source_pos = step_positions.get(flow.source_ref)
        target_pos = step_positions.get(flow.target_ref)

        if not source_pos or not target_pos:
            continue

        waypoints = []
        # Check for loop/backward flow
        if target_pos["grid_x"] <= source_pos["grid_x"]:
            # Route below: Source Bottom -> Down -> Left -> Target Bottom
            start_x = source_pos["x_center"]
            start_y = source_pos["y_center"] + (source_pos["height"] / 2)
            end_x = target_pos["x_center"]
            end_y = target_pos["y_center"] + (target_pos["height"] / 2)
            
            # Find a Y that is clearly below both shapes
            below_y = max(start_y, end_y) + 40
            
            waypoints = [
                (start_x, start_y),
                (start_x, below_y),
                (end_x, below_y),
                (end_x, end_y)
            ]
        else:
            # Normal Z-Shape: Source Right -> Mid-X/Start-Y -> Mid-X/End-Y -> Target Left
            start_x = source_pos["x_center"] + (source_pos["width"] / 2)
            start_y = source_pos["y_center"]
            end_x = target_pos["x_center"] - (target_pos["width"] / 2)
            end_y = target_pos["y_center"]
            
            mid_x = (start_x + end_x) / 2
            waypoints = [
                (start_x, start_y),
                (mid_x, start_y),
                (mid_x, end_y),
                (end_x, end_y)
            ]

        for wp in waypoints:
            ET.SubElement(
                edge_elem, f"{{{di_ns}}}waypoint", {"x": str(wp[0]), "y": str(wp[1])}
            )

        # Add Label if flow_name exists
        if flow.flow_name and waypoints:
            label_elem = ET.SubElement(edge_elem, f"{{{bpmndi_ns}}}BPMNLabel")
            # Place label slightly above the first horizontal segment
            start_x, start_y = waypoints[0]
            label_x = start_x + 20
            label_y = start_y - 20
            ET.SubElement(
                label_elem,
                f"{{{dc_ns}}}Bounds",
                {"x": str(label_x), "y": str(label_y), "width": "80", "height": "20"},
            )

    # Convert to String and Pretty Print
    xml_str = ET.tostring(root, encoding="utf-8")
    dom = xml.dom.minidom.parseString(xml_str)
    return dom.toprettyxml(indent="  ")
