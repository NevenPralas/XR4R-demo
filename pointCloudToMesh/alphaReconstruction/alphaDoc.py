import open3d as o3d
import numpy as np
import sys

#bunny = o3d.data.BunnyMesh()
#mesh = o3d.io.read_triangle_mesh(bunny.path)
#mesh.compute_vertex_normals()
#pcd = mesh.sample_points_poisson_disk(750)

def create_mesh_from_pointcloud(input_file, output_file="mesh_output.ply"):

    pcd = o3d.io.read_point_cloud(input_file)
    o3d.visualization.draw_geometries([pcd])
    alpha = 0.03
    print(f"alpha={alpha:.3f}")
    mesh = o3d.geometry.TriangleMesh.create_from_point_cloud_alpha_shape(pcd, alpha)
    mesh.compute_vertex_normals()
    o3d.visualization.draw_geometries([mesh], mesh_show_back_face=True)

    tetra_mesh, pt_map = o3d.geometry.TetraMesh.create_from_point_cloud(pcd)
    for alpha in np.logspace(np.log10(0.5), np.log10(0.01), num=4):
        print(f"alpha={alpha:.3f}")
        mesh = o3d.geometry.TriangleMesh.create_from_point_cloud_alpha_shape(
            pcd, alpha, tetra_mesh, pt_map)
        mesh.compute_vertex_normals()
        o3d.visualization.draw_geometries([mesh], mesh_show_back_face=True)

# Poziv iz terminala
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python alphaDoc.py path/to/input.ply [output.ply]")
        sys.exit(1)

    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else "mesh_output.ply"
    
    create_mesh_from_pointcloud(input_file, output_file)