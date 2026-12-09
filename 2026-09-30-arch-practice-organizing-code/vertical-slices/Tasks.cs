var db = new Db();
var mediator = new Mediator()
    .Register<AddTask.Command, string>(new AddTask.Handler(db))
    .Register<CompleteTask.Command, string>(new CompleteTask.Handler(db))
    .Register<ListOpenTasks.Query, string>(new ListOpenTasks.Handler(db));

Console.WriteLine(mediator.Send<AddTask.Command, string>(new("Write the post")));
Console.WriteLine(mediator.Send<AddTask.Command, string>(new("")));
Console.WriteLine(mediator.Send<AddTask.Command, string>(new("Run every snippet")));
Console.WriteLine(mediator.Send<CompleteTask.Command, string>(new(1)));
Console.WriteLine(mediator.Send<ListOpenTasks.Query, string>(new()));

// ---- Features/AddTask: everything for this use case, in one place ----
static class AddTask
{
    public record Command(string Title);

    public sealed class Handler(Db db) : IHandler<Command, string>
    {
        public string Handle(Command cmd)
        {
            if (string.IsNullOrWhiteSpace(cmd.Title)) return "AddTask: title is required";
            var id = db.Tasks.Count + 1;
            db.Tasks.Add(new TaskRow(id, cmd.Title.Trim(), Done: false));
            return $"AddTask: #{id} created";
        }
    }
}

// ---- Features/CompleteTask ----
static class CompleteTask
{
    public record Command(int Id);

    public sealed class Handler(Db db) : IHandler<Command, string>
    {
        public string Handle(Command cmd)
        {
            var i = db.Tasks.FindIndex(t => t.Id == cmd.Id);
            if (i < 0) return $"CompleteTask: #{cmd.Id} not found";
            db.Tasks[i] = db.Tasks[i] with { Done = true };
            return $"CompleteTask: #{cmd.Id} done";
        }
    }
}

// ---- Features/ListOpenTasks: a read slice can skip the domain model entirely ----
static class ListOpenTasks
{
    public record Query;

    public sealed class Handler(Db db) : IHandler<Query, string>
    {
        public string Handle(Query _) =>
            "Open: " + string.Join(", ", db.Tasks.Where(t => !t.Done).Select(t => $"#{t.Id} {t.Title}"));
    }
}

// ---- Shared plumbing: kept deliberately thin ----
record TaskRow(int Id, string Title, bool Done);
sealed class Db { public List<TaskRow> Tasks { get; } = []; }

interface IHandler<in TRequest, out TResponse> { TResponse Handle(TRequest request); }

sealed class Mediator
{
    private readonly Dictionary<Type, object> _handlers = [];

    public Mediator Register<TRequest, TResponse>(IHandler<TRequest, TResponse> handler)
    {
        _handlers[typeof(TRequest)] = handler;
        return this;
    }

    public TResponse Send<TRequest, TResponse>(TRequest request) =>
        ((IHandler<TRequest, TResponse>)_handlers[typeof(TRequest)]).Handle(request);
}
