import abc

class Scheduler(abc.ABC):
    @abc.abstractmethod
    def schedule(self, spec):
        pass
    
    @abc.abstractmethod
    def deschedule(self, job_id):
        pass

class DockerScheduler(Scheduler):
    def schedule(self, spec):
        print(f"DockerScheduler: Starting container for {spec['id']}")
        # Integration with Docker SDK would go here
        return "docker_container_id"

    def deschedule(self, job_id):
        print(f"DockerScheduler: Stopping container {job_id}")

class K8sScheduler(Scheduler):
    def schedule(self, spec):
        print(f"K8sScheduler: Creating pod for {spec['id']}")
        # Integration with Kubernetes client would go here
        return "k8s_pod_name"

    def deschedule(self, job_id):
        print(f"K8sScheduler: Deleting pod {job_id}")
