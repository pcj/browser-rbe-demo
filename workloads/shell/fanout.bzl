"""Independent commands for measuring scheduling and action setup costs."""

def short_actions(name, count):
    labels = []
    for index in range(count):
        shard = "%s_%s" % (name, index)
        native.genrule(
            name = shard,
            outs = [shard + ".txt"],
            cmd = "printf 'shard %s\\n' > '$@'" % index,
        )
        labels.append(":" + shard)
    native.filegroup(name = name, srcs = labels)
