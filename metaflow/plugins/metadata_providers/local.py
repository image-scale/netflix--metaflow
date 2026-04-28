"""Local metadata provider"""


class LocalMetadataProvider:
    """Local metadata storage"""

    @staticmethod
    def _deduce_run_id_from_meta_dir(meta_path, sub_type):
        """Deduce run ID from metadata directory path.

        Args:
            meta_path: Path like ".metaflow/FlowName/RunID/step/task/_meta"
            sub_type: One of "flow", "run", "step", "task"

        Returns:
            The run_id if it can be determined, else None
        """
        # Path structure:
        # flow: .metaflow/FlowName/_meta
        # run:  .metaflow/FlowName/RunID/_meta
        # step: .metaflow/FlowName/RunID/StepName/_meta
        # task: .metaflow/FlowName/RunID/StepName/TaskID/_meta

        # Split the path
        parts = meta_path.replace("\\", "/").split("/")

        # Remove empty parts and _meta
        parts = [p for p in parts if p and p != "_meta"]

        # For flow type, there's no run_id
        if sub_type == "flow":
            return None

        # For run, step, task - the run_id is at index 2 (after .metaflow and FlowName)
        # parts[0] = .metaflow
        # parts[1] = FlowName
        # parts[2] = RunID
        if len(parts) >= 3:
            return parts[2]

        return None
