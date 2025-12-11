import open3d as o3d
import numpy as np
import sys
import matplotlib.pyplot as plt

#bunny = o3d.data.BunnyMesh()
#gt_mesh = o3d.io.read_triangle_mesh(bunny.path)

#pcd = gt_mesh.sample_points_poisson_disk(5000)
#pcd.normals = o3d.utility.Vector3dVector(np.zeros(
#    (1, 3)))  # invalidate existing normals

#pcd.estimate_normals()
#o3d.visualization.draw_geometries([pcd], point_show_normal=True)

#pcd.orient_normals_consistent_tangent_plane(100)
#o3d.visualization.draw_geometries([pcd], point_show_normal=True)

def create_mesh_from_pointcloud(input_file, output_file="mesh_output.ply"):
    pcd = o3d.io.read_point_cloud(input_file)
    # Ocisti point cloud i osiguraj ispravne normale
    pcd.remove_non_finite_points()
    pcd.remove_duplicated_points()

    
    # Estimating normals
    pcd.estimate_normals(
        search_param=o3d.geometry.KDTreeSearchParamHybrid(
            radius=0.1, max_nn=30
        )
    )
    
    # Orienting normals
    pcd.orient_normals_consistent_tangent_plane(50)
    o3d.visualization.draw_geometries([pcd], point_show_normal=True) # vizualizacija normala

    print(pcd)
    o3d.visualization.draw_geometries([pcd]) # vizualizacija point cloud-a
    
    # Poisson surface reconstruction
    with o3d.utility.VerbosityContextManager(
            o3d.utility.VerbosityLevel.Debug) as cm:
        mesh, densities = o3d.geometry.TriangleMesh.create_from_point_cloud_poisson(
            pcd, depth=9)  
    print(mesh)
    o3d.visualization.draw_geometries([mesh]) # vizualizacija mesha

    # Visualize densities
    densities = np.asarray(densities)
    density_colors = plt.get_cmap('plasma')(
        (densities - densities.min()) / (densities.max() - densities.min()))
    density_colors = density_colors[:, :3]
    density_mesh = o3d.geometry.TriangleMesh()
    density_mesh.vertices = mesh.vertices
    density_mesh.triangles = mesh.triangles
    density_mesh.triangle_normals = mesh.triangle_normals
    density_mesh.vertex_colors = o3d.utility.Vector3dVector(density_colors)
    o3d.visualization.draw_geometries([density_mesh],
                                      zoom=0.664,
                                      front=[-0.4761, -0.4698, -0.7434],
                                      lookat=[1.8900, 3.2596, 0.9284],
                                      up=[0.2304, -0.8825, 0.4101])
    
    # Remove low density vertices
    vertices_to_remove = densities < np.quantile(densities, 0.01)
    mesh.remove_vertices_by_mask(vertices_to_remove)
    print(mesh)
    o3d.visualization.draw_geometries([mesh],
                                      zoom=0.664,
                                      front=[-0.4761, -0.4698, -0.7434],
                                      lookat=[1.8900, 3.2596, 0.9284],
                                      up=[0.2304, -0.8825, 0.4101])

    print(f"Saving mesh to {output_file}...") # Saving mesh
    success = o3d.io.write_triangle_mesh(output_file, mesh)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python ballDoc.py path/to/input.ply [output.ply]")
        sys.exit(1)

    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else "mesh_output.ply"
    
    create_mesh_from_pointcloud(input_file, output_file)