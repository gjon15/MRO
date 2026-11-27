// Topic 7: finite buffer and losses.

//Imports
import org.omnetpp.queueing.PassiveQueue;
import org.omnetpp.queueing.Queue;
import org.omnetpp.queueing.Server;
import org.omnetpp.queueing.Sink;
import org.omnetpp.queueing.Source;

// M/M/1/K: one queue with a built-in server
network MM1K
{
    parameters:
        int K;  // system size = waiting places + 1 server
        @display("bgb=420,160");
    submodules:
        source: Source {
            @display("p=69.7,79.54");
        }
        queue: Queue {
            capacity = parent.K - 1;  // capacity counts only WAITING jobs
            @display("p=210,80");
        }
        sink: Sink {
            @display("p=350,80");
        }
    connections:
        source.out --> queue.in++;
        queue.out --> sink.in++;
}

// M/M/2/K: one waiting line and two servers
network MM2K
{
    parameters:
        int K;  // system size = waiting places + 2 servers (K >= 3, see README)
        @display("bgb=540,220");
    submodules:
        source: Source {
            @display("p=70,110");
        }
        queue: PassiveQueue {
            capacity = parent.K - 2;  // capacity counts only WAITING jobs
            @display("p=194,110");
        }
        server1: Server {
            @display("p=340,60");
        }
        server2: Server {
            @display("p=340,160");
        }
        sink: Sink {
            @display("p=470,110");
        }
    connections:
        source.out --> queue.in++;
        queue.out++ --> server1.in++;
        queue.out++ --> server2.in++;
        server1.out --> sink.in++;
        server2.out --> sink.in++;
}
