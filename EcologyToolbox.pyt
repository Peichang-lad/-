import os


class Toolbox(object):
    def __init__(self):
        self.label = "Ecological Sensitivity Toolbox"
        self.alias = "eco_sensitivity"
        self.tools = [EcoSensitivityTool]


class EcoSensitivityTool(object):
    def __init__(self):
        self.label = "Ecological Sensitivity Evaluation"
        self.description = "Run ecological sensitivity evaluation from a config JSON."
        self.canRunInBackground = False

    def getParameterInfo(self):
        import arcpy

        params = []
        config_param = arcpy.Parameter(
            displayName="Project Config (JSON)",
            name="config_json",
            datatype="DEFile",
            parameterType="Required",
            direction="Input",
        )
        config_param.filter.list = ["json"]
        params.append(config_param)
        return params

    def execute(self, parameters, messages):
        config_path = parameters[0].valueAsText
        if not os.path.exists(config_path):
            raise ValueError("Config file not found.")

        from eco_tool.config import ProjectConfig
        from eco_tool.pipeline import run_project
        from eco_tool.utils import read_json

        data = read_json(config_path)
        config = ProjectConfig.from_dict(data)
        run_project(config)
        return
