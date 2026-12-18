import jenkins.model.Jenkins
Jenkins.instance.setNumExecutors(0)
Jenkins.instance.save()
println "Built-in node executors set to 0"
