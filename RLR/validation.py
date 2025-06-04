import json

def load_graph(input_file):

    graph = {}
    with open(input_file, 'r') as f:
        for line in f:
            vertex, data = line.strip().split('\t')
            graph[vertex] = json.loads(data)
    return graph

def load_cover(output_file):
    # print("load cover from : ", output_file)
    cover = set()
    total_cost = 0
    with open(output_file, 'r') as f:
        for line in f:
            # key, value = line.strip(" ")
            # print(line.strip())
            key, value = line.strip().split('\t')
            # print(key)
            key = key.strip('"')
            value = value.strip('"')
            # print('cover')
            # assert(key == "cover" )
            if key == 'cover':
                # print(1)
                cover.add(value)
            # elif key == "sum_cost":
                # total_cost = int(value)
    # print("load cover : ", cover)
    return cover, total_cost

def verify_vertex_cover(graph, cover):
    # print("cover : ", cover)
    for vertex, data in graph.items():
        neighbors = data["neighbors"]
        if vertex not in cover and not any(neighbor in cover for neighbor in neighbors):
            return False
    return True

def calculate_cover_cost(graph, cover):
    # print(graph)
    # print(cover)
    print("sum" , sum(graph[vertex]["weight"] for vertex in cover))
    return sum(graph[vertex]["weight"] for vertex in cover)

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Verify the correctness of a vertex cover.")
    parser.add_argument("input_file", type=str, help="Path to the input graph file.")
    parser.add_argument("output_file", type=str, help="Path to the output vertex cover file.")
    args = parser.parse_args()

    # Load the graph and the vertex cover
    graph = load_graph(args.input_file)
    cover, reported_cost = load_cover(args.output_file)

    # Verify the vertex cover
    is_valid = verify_vertex_cover(graph, cover)
    # calculated_cost = calculate_cover_cost(graph, cover)

    if is_valid:
        print("Vertex cover is valid.")
    else:
        print("Vertex cover is invalid.")