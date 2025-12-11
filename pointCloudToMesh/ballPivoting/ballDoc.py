import open3d as o3d
import sys

def create_mesh_from_pointcloud(input_file, output_file="mesh_output.ply"):
    
    #bunny = o3d.data.BunnyMesh()
    #gt_mesh = o3d.io.read_triangle_mesh(bunny.path)
    #gt_mesh.compute_vertex_normals()
    #pcd = gt_mesh.sample_points_poisson_disk(3000)
    pcd = o3d.io.read_point_cloud(input_file)

    #pcd.remove_non_finite_points()
    #pcd.remove_duplicated_points()

    # Estimating normals
    pcd.estimate_normals(
        search_param=o3d.geometry.KDTreeSearchParamHybrid(
            radius=0.1, max_nn=30
        )
    )
    
    # Orienting normals
    pcd.orient_normals_consistent_tangent_plane(50)
    o3d.visualization.draw_geometries([pcd], point_show_normal=True) # vizualizacija normala

    o3d.visualization.draw_geometries([pcd]) # vizualizacija point cloud-a

    radii = [0.005, 0.01, 0.02, 0.04]
    rec_mesh = o3d.geometry.TriangleMesh.create_from_point_cloud_ball_pivoting(
        pcd, o3d.utility.DoubleVector(radii))
    rec_mesh.compute_vertex_normals()
    o3d.visualization.draw_geometries([rec_mesh], mesh_show_back_face=True)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python ballDoc.py path/to/input.ply [output.ply]")
        sys.exit(1)

    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else "mesh_output.ply"
    
    create_mesh_from_pointcloud(input_file, output_file)